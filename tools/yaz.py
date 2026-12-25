def separate(d):
    size=int.from_bytes(d[4:8],'big')
    i=16
    out=bytearray(d[:16])
    while size>0:
        flag=d[i]
        i+=1
        for bit in range(7,-1,-1):
            if flag>>bit&1:
                out.extend((1,d[i]))
                i+=1
                size-=1
            else:
                n=d[i]>>4
                size-=n+2 if n else d[i+2]+18
                length=2 if n else 3
                out.append(0)
                out.extend(d[i:i+length])
                i+=length
            if size<=0:break
    return out

def combine(d,n):
    out=bytearray(d[:16])
    i=16
    while i<len(d):
        j=len(out)
        out.append(0)
        for bit in range(7,-1,-1):
            if i>=len(d):break
            tag=d[i]
            i+=1
            out[j]|=tag<<bit
            length=1 if tag else (2 if d[i]>>4 else 3)
            out.extend(d[i:i+length])
            i+=length
    return bytes(out).ljust(n,b'\0')
