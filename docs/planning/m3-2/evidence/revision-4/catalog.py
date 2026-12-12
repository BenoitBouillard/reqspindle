"""Compact Git index admission and a physical-OFS planning probe (Linux)."""
from array import array
from bisect import bisect_left
from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time
import zlib

from reqspindle.filesystem import open_directory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"revision-3"))
import backend as previous

git = previous.git
require = previous.require
Refusal = previous.Refusal
read_at = previous.read_at
header = previous.header
ge = previous.ge
integer = previous.integer


def sorted_rows(offsets):
    """Fixed-width radix permutation. No Python int object retained per catalog row."""
    src, dst = array("I",range(len(offsets))), array("I",[0])*len(offsets)
    shift = 0
    maximum = max(offsets,default=0)
    while maximum >> shift:
        counts = [0]*256
        for row in src:
            counts[(offsets[row] >> shift)&255] += 1
        total = 0
        for i,count in enumerate(counts):
            counts[i],total = total,total+count
        for row in src:
            bucket = (offsets[row] >> shift)&255
            dst[counts[bucket]] = row
            counts[bucket] += 1
        src,dst = dst,src
        shift += 8
    return src


@dataclass
class Accounting:
    entries_limit: int = 2_000_000
    metadata_limit: int = 128 << 20
    entries: int = 0
    metadata: int = 0
    requests: int = 0
    physical_frames: int = 0
    compressed: int = 0
    inflated: int = 0
    reconstructed: int = 0
    packed_work: int = 0
    delivered: int = 0
    scratch: int = 0
    child_calls: int = 0
    child_peak_kib: int = 0
    child_cpu_seconds: float = 0

    def admit(self, field, amount, limit):
        after = getattr(self,field)+amount
        require(after <= limit,"LIMIT_EXCEEDED:"+field)
        setattr(self,field,after)

    def charge_work(self, phase, amount):
        self.admit("packed_work",amount,512<<20)
        setattr(self,phase,getattr(self,phase)+amount)

    def metadata_read(self, amount):
        self.admit("metadata",amount,self.metadata_limit)


class Catalog:
    def __init__(self,parent,stem,fmt,ledger,stack):
        self.fmt = fmt
        self.width = w = hashlib.new(fmt).digest_size
        self.ledger = ledger
        self.pack, pi = stack.enter_context(parent.file(stem+".pack"))
        index, ii = stack.enter_context(parent.file(stem+".idx"))
        self.end = pi.st_size-w
        ledger.metadata_read(12+w)
        pack_head = read_at(self.pack,0,12)
        require(pack_head[:8] in (b"PACK\0\0\0\x02",b"PACK\0\0\0\x03"))
        count = integer(pack_head[8:])
        ledger.admit("entries",count,ledger.entries_limit)
        ledger.metadata_read(ii.st_size)
        self.raw = raw = read_at(index,0,ii.st_size)
        view = memoryview(raw)
        digest = hashlib.new(fmt)
        digest.update(view[:-w])
        require(digest.digest()==raw[-w:] and read_at(self.pack,self.end,w)==raw[-2*w:-w])
        self.v2 = raw.startswith(b"\xfftOc\0\0\0\x02")
        require(self.v2 or (fmt=="sha1" and not raw.startswith(b"\xfftOc")))
        fan = 8 if self.v2 else 0
        self.start = fan+1024
        require(integer(raw[self.start-4:self.start])==count)
        self.count = count
        self.stride = w if self.v2 else w+4
        self.crc_start = self.start+w*count
        self.off_start = self.crc_start+4*count
        self.large_start = self.off_start+4*count
        if self.v2:
            large_bytes = len(raw)-2*w-self.large_start
            require(large_bytes>=0 and large_bytes%8==0)
            used = bytearray(large_bytes//8)
        else:
            require(len(raw)==self.start+(w+4)*count+2*w)
            used = bytearray()
        histogram = [0]*256
        self.offset_table = offsets = array("Q")
        prior = b""
        for i in range(count):
            oid = self.oid(i)
            require(oid>prior)
            prior = oid
            histogram[oid[0]] += 1
            base = self.off_start+i*4 if self.v2 else self.start+i*self.stride
            offset = integer(raw[base:base+4])
            if self.v2 and offset >> 31:
                slot = offset & 0x7fffffff
                require(slot<len(used) and not used[slot])
                used[slot]=1
                cursor=self.large_start+slot*8
                offset=integer(raw[cursor:cursor+8])
            require(12<=offset<self.end)
            offsets.append(offset)
        require(all(used))
        running = 0
        for bucket,number in enumerate(histogram):
            running += number
            require(integer(raw[fan+bucket*4:fan+bucket*4+4])==running)
        self.sorted = sorted_rows(offsets)
        require((offsets[self.sorted[0]] if count else self.end)==12)
        for i in range(1,count):
            require(offsets[self.sorted[i-1]]<offsets[self.sorted[i]])
        self.observed = (pi.st_dev,pi.st_ino,pi.st_size,pi.st_mtime_ns,
                         ii.st_dev,ii.st_ino,ii.st_size,ii.st_mtime_ns,raw[-2*w:])
        self.retained = len(raw)+offsets.buffer_info()[1]*offsets.itemsize + len(self.sorted)*self.sorted.itemsize

    def oid(self,i):
        start = self.start+i*self.stride+(0 if self.v2 else 4)
        return self.raw[start:start+self.width]

    def row(self,oid):
        lo,hi = 0,self.count
        while lo<hi:
            mid=(lo+hi)//2
            name=self.oid(mid)
            if name==oid:
                return mid
            if name<oid:
                lo=mid+1
            else:
                hi=mid
        raise Refusal("REQUIRED_OBJECT_MISSING")

    def index_for_offset(self,offset):
        index = bisect_left(self.sorted,offset,key=self.offset_table.__getitem__)
        require(index<len(self.sorted) and self.offset_table[self.sorted[index]]==offset)
        return self.sorted[index]

    def read(self,row):
        offset = self.offset_table[row]
        pos=bisect_left(self.sorted,offset,key=self.offset_table.__getitem__)
        end=self.offset_table[self.sorted[pos+1]] if pos+1<len(self.sorted) else self.end
        limit = 16<<20
        self.ledger.admit("physical_frames",1,100_000)
        self.ledger.charge_work("compressed",end-offset)
        require(end-offset<=limit,"LIMIT_EXCEEDED:frame")
        wire = read_at(self.pack,offset,end-offset)
        if self.v2:
            i=self.crc_start+row*4
            require(zlib.crc32(wire)==integer(self.raw[i:i+4]))
        kind,length,cursor = header(self.pack,offset,end)
        cursor -= offset
        base = None
        if kind==6:
            part=wire[cursor]
            distance=part&127
            cursor+=1
            while part&128:
                require(cursor<len(wire) and distance<=offset)
                part=wire[cursor]
                distance=((distance+1)<<7)+(part&127)
                cursor+=1
            require(12<=offset-distance<offset)
            base=self.index_for_offset(offset-distance)
        elif kind==7:
            base=wire[cursor:cursor+self.width]
            require(len(base)==self.width)
            cursor+=self.width
        else:
            require(kind in (1,2,3,4))
        require(length<=limit,"LIMIT_EXCEEDED:frame")
        self.ledger.charge_work("inflated",length)
        decoder=zlib.decompressobj()
        expanded=decoder.decompress(wire[cursor:],length+1)
        require(decoder.eof and len(expanded)==length and not decoder.unused_data)
        size=length
        source_size=None
        if base is not None:
            source_size, i=previous.read_varint(expanded)
            size, i=previous.read_varint(expanded,i)
            require(i<len(expanded))
            require(size<=limit,"LIMIT_EXCEEDED:reconstruction")
        self.ledger.charge_work("reconstructed",2*size)
        return kind,length,wire[cursor:],base,size,source_size


def observed(repo,ledger,stack,fmt):
    root=stack.enter_context(open_directory(repo))
    for segment in (".git","objects","pack"):
        root=stack.enter_context(root.directory(segment))
    stems=sorted(name[:-4] for name in root.names() if name.endswith(".idx"))
    require(stems)
    return [Catalog(root,stem,fmt,ledger,stack) for stem in stems]


def digest_oid(fmt,raw):
    return hashlib.new(fmt,b"blob "+str(len(raw)).encode()+b"\0"+raw).digest()


def measured_git(ledger,scratch,*args,data=b"",output_limit=1024):
    with tempfile.TemporaryFile() as queue, tempfile.TemporaryFile() as output:
        queue.write(data)
        queue.seek(0)
        child=subprocess.Popen([previous.GIT,"-C",str(scratch),*args],stdin=queue,stdout=output,env=previous.ENV)
        _, status, usage=os.wait4(child.pid,0)
        child.returncode=os.waitstatus_to_exitcode(status)
        ledger.child_calls+=1
        ledger.child_peak_kib=max(ledger.child_peak_kib,usage.ru_maxrss)
        ledger.child_cpu_seconds=round(ledger.child_cpu_seconds+usage.ru_stime+usage.ru_utime,6)
        require(child.returncode==0 and output.tell()<=output_limit)
        output.seek(0)
        return output.read()

def scratch_read(catalog, oid, scratch, *, logical_cache):
    ledger=catalog.ledger
    ledger.admit("requests",1,100_000)
    if oid in logical_cache:
        raw = logical_cache[oid]
        ledger.admit("delivered",len(raw),512<<20)
        return raw,[]
    selected={}
    seen=set()
    physical=[]
    def visit(row):
        require(row not in seen and len(seen)<64)
        seen.add(row)
        kind,length,compressed,base,size,source_size=catalog.read(row)
        physical.append((kind,catalog.offset_table[row]))
        if base is None:
            record=previous.pack_header(kind,length)+compressed
        else:
            # OFS always visits the physical locator, even when its logical
            # identity has already been verified from a different copy.
            target_row=base if kind==6 else catalog.row(base)
            base_size=visit(target_row)
            require(source_size==base_size)
            record=previous.pack_header(7,length)+catalog.oid(target_row)+compressed
        selected[row]=record
        return size
    size=visit(catalog.row(oid))
    slice_len=12+catalog.width+sum(map(len,selected.values()))
    require(slice_len<=16<<20,"LIMIT_EXCEEDED:slice")
    ledger.admit("scratch",slice_len,512<<20)
    body=b"PACK"+ge(2)+ge(len(selected))+b"".join(selected.values())
    data=body+hashlib.new(catalog.fmt,body).digest()
    measured_git(ledger,scratch,"init","-q","--object-format="+catalog.fmt)
    measured_git(ledger,scratch,"-c","pack.threads=1","index-pack","--stdin",data=data)
    raw=measured_git(ledger,scratch,"cat-file","blob",oid.hex(),output_limit=size)
    require(len(raw)==size and digest_oid(catalog.fmt,raw)==oid)
    ledger.admit("delivered",len(raw),512<<20)
    return raw,physical


def scale(base):
    repo=base/"large"
    repo.mkdir()
    git(repo,"init","-q")
    total=180_000
    with tempfile.TemporaryFile() as batch:
        for i in range(total):
            payload=f"Catalog fixture {i:07d} independently addressable blob\n".encode()
            batch.write(b"blob\ndata "+str(len(payload)).encode()+b"\n"+payload+b"\n")
        batch.write(b"done\n")
        batch.seek(0)
        subprocess.run([previous.GIT,"-C",str(repo),"fast-import","--quiet"],
                       stdin=batch,env=previous.ENV,check=True)
    pack_dir=repo/".git/objects/pack"
    pairs=sorted(pack_dir.glob("*.idx"))
    # Fast-import may leave objects loose on small fixtures; this fixture
    # requires ordinary Git-generated packs.
    assert pairs and len(pairs)==1
    psize=sum(p.stat().st_size for p in pack_dir.glob("*.pack"))
    msize=sum(p.stat().st_size for p in pairs)
    index_size=msize+32
    ledger=Accounting(entries_limit=total*2,metadata_limit=index_size*2)
    raw=b"Catalog fixture 0012345 independently addressable blob\n"
    target=digest_oid("sha1",raw)
    samples=[]
    started=time.perf_counter()
    for i in range(2):
        stage=time.perf_counter()
        with ExitStack() as stack:
            catalog,=observed(repo,ledger,stack,"sha1")
            samples.append(catalog.observed)
            print("observation",i+1,"entries",catalog.count,"retained_bytes",catalog.retained,
                  "admission_seconds",round(time.perf_counter()-stage,4),
                  "parent_peak_kib",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            if i==0:
                scratch=base/"scratch"
                scratch.mkdir()
                received,_=scratch_read(catalog,target,scratch,logical_cache={})
                assert received==raw
            del catalog
    assert samples[0]==samples[1] and ledger.entries==total*2 and ledger.metadata==index_size*2
    assert ledger.packed_work==ledger.compressed+ledger.inflated+ledger.reconstructed
    assert ledger.requests==1 and ledger.delivered==len(raw) and ledger.child_calls==3
    print("scale", "source_pack_bytes",psize,"ledger",vars(ledger),
          "seconds",round(time.perf_counter()-started,4),
          "child_high_water_kib",resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    for field in ("entries","metadata"):
        options={"entries_limit":total*2,"metadata_limit":index_size*2}
        options[field+"_limit"]-=1
        bounded=Accounting(**options)
        with ExitStack() as stack:
            observed(repo,bounded,stack,"sha1")
        try:
            with ExitStack() as stack:
                observed(repo,bounded,stack,"sha1")
        except Refusal as fault:
            assert str(fault)=="LIMIT_EXCEEDED:"+field
            print("one-over refusal",str(fault),"last_admitted",getattr(bounded,field))
        else:
            raise AssertionError("excess admitted")


def encoding(base,fmt,index,representation):
    source=base/"source"
    source.mkdir()
    git(source,"init","-q","--object-format="+fmt)
    common=b"".join(hashlib.sha256(str(i).encode()).hexdigest().encode()+b"\n" for i in range(800))
    values={}
    for i in range(12):
        raw=common[:12000]+str(i).encode()+common[12000:]
        oid=bytes.fromhex(git(source,"hash-object","-w","--stdin",data=raw).decode().strip())
        values[oid]=raw
    packs=source/".git/objects/pack"
    opts=["--delta-base-offset"] if representation=="OFS" else []
    git(source,"pack-objects","--window=20","--depth=10","--index-version="+str(index),
        *opts,str(packs/"pack"),data=b"\n".join(x.hex().encode() for x in values)+b"\n")
    index_path,=packs.glob("*.idx")
    pack_path=index_path.with_suffix(".pack")
    ledger=Accounting()
    with ExitStack() as stack:
        cat,=observed(source,ledger,stack,fmt)
        desired=6 if representation=="OFS" else 7
        for oid in values:
            row=cat.row(oid)
            offset=cat.offset_table[row]
            if header(cat.pack,offset,cat.end)[0]==desired:
                break
        else:
            raise AssertionError("intended native Git delta not produced")
        scratch=base/"scratch"
        scratch.mkdir()
        _,_,_,base_reference,_,_=cat.read(row)
        base_row=base_reference if desired==6 else cat.row(base_reference)
        base_oid=cat.oid(base_row)
        base_offset=cat.offset_table[base_row]
        # Independently verify the existing loose representation before
        # introducing it to the prototype's logical cache.
        loose=source/".git/objects"/base_oid.hex()[:2]/base_oid.hex()[2:]
        assert loose.is_file()
        loose_data=zlib.decompress(loose.read_bytes()).split(b"\0",1)[1]
        assert loose_data==values[base_oid] and digest_oid(fmt,loose_data)==base_oid
        actual,physical=scratch_read(cat,oid,scratch,logical_cache={base_oid:loose_data})
        assert actual==values[oid] and (desired,offset) in physical
        assert base_offset in {pos for _,pos in physical}
        print("parity",fmt,"idx-v"+str(index),representation,"entries",cat.count,
              "bytes",len(actual),"physical_frames",len(physical),"verified_loose",len(loose_data))
    if representation=="OFS":
        packed=bytearray(pack_path.read_bytes())
        packed[base_offset]^=1
        pack_path.chmod(0o600)
        pack_path.write_bytes(packed)
        with ExitStack() as stack:
            cat,=observed(source,ledger,stack,fmt)
            before=ledger.child_calls
            try:
                scratch_read(cat,oid,scratch,logical_cache={base_oid:loose_data})
            except Refusal as fault:
                assert str(fault)=="GIT_INSPECTION_FAILED" and ledger.child_calls==before
                print("OFS physical corruption refused despite verified logical duplicate",fmt)
            else:
                raise AssertionError("physical dependency bypassed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-catalog-") as work:
        root=Path(work)
        if sys.argv[1]=="scale":
            scale(root)
        elif sys.argv[1]=="parity":
            variants=(("sha1",1,"REF"),("sha1",2,"OFS"),("sha256",2,"OFS"),("sha256",2,"REF"))
            for i,variant in enumerate(variants):
                folder=root/str(i)
                folder.mkdir()
                encoding(folder,*variant)
        else:
            raise SystemExit("use scale or parity")
