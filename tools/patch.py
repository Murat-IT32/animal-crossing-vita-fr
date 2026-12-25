import lzma
from dialogues import corriger
from yaz import separate, combine
from pathlib import Path
import hashlib, json, mmap, os, shutil, struct, sys, tempfile, zlib
root = Path(__file__).resolve().parent
def digest(b):
    return hashlib.sha256(b).hexdigest()

def apply_delta(original,stream,name,expected):
    n=len(original)
    if name=="foresta":original=separate(original)
    result=bytearray()
    i=0
    while i<len(stream):
        literal,src,count=struct.unpack_from('>III',stream,i)
        i+=12
        if i+literal>len(stream) or src+count>len(original) or len(result)+literal+count>2*n:
            raise ValueError('Donnees de patch invalides.')
        result.extend(stream[i:i+literal])
        i+=literal
        result.extend(original[src:src+count])
    if name=="foresta":result=combine(result,n)
    if len(result)!=n or digest(result)!=expected:
        raise ValueError('Verification impossible pour '+name)
    return result

def menus(data):
    s=separate(data)
    last=0
    a=bytearray()
    for p,i,h in json.loads((root/'edit.json').read_text()):
        a+=s[last:p]+bytes.fromhex(h)
        last=i
    a+=s[last:]
    result=combine(a,len(data))
    if digest(result)!=final_hash:
        raise ValueError('Verification des menus impossible')
    return result

final_hash='a254353cd3c56af98c446cbb744fd3af2ab8c9f92e561ed5d614ea33c3600d7e'
v41='216ba9eba3386781895f264b0bf5589e4e0b637c4e9ab6d5467f38c8fd22f900'
v42='cd1f20cf7564c2a7499ce980d978d99eee57c343d3d1063458e3bde04a6cb46d'
def apply(source):
    target = source.with_name('Animal_Crossing_FR_1.0.iso')
    patches = lzma.decompress((root/'patch.dat').read_bytes())
    index = json.loads((root/'index.json').read_text())
    # Compléter la mise à jour cumulative par celle du titre.
    label,tag,n,original_hash,_=index[-1]
    title=(root/'titre.dat').read_bytes()
    title_hash='af5d347bf6151e1d62ab18b57abe2f89a7250ce20f591c0f55d1c6218a12bdf7'
    index[-1][-1][title_hash]=[0,0]
    target_hash='2b5c996b63c1157da5852371437214bf54fae634641c95f1c11825f50a0e96df'
    index[-1][-1][target_hash]=[0,0]
    updates=json.loads((root/'update.json').read_text())
    for line in index:line[-1][updates[line[0]][1]]=[0,0]
    signhash='2a91f6402a0f43b79a8527a5c840809223af299e43c2e63156fcf92f4985ea26'
    index[-1][-1][signhash]=[0,0]
    changes = []
    with source.open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as disk:
        if disk[:6]!=b'GAFE01' or disk[28:32]!=bytes.fromhex('c2339f3d'):
            raise ValueError('ISO GameCube USA GAFE01 non compressee requise.')
        for name,tag,n,expected,variants in index:
            if name=='forest_2nd': variants.update({v41:None,v42:None})
            if name=='foresta': variants[final_hash]=None
            start = -1
            hits = []
            while True:
                start=disk.find(bytes.fromhex(tag), start+1)
                if start<0: break
                key=digest(disk[start:start+n])
                if key in variants: hits.append((start,key))
            if len(hits)!=1:
                raise ValueError('Version non reconnue ou ambigue pour '+name+'. Utilisez votre ISO USA originale.')
            pos,key=hits[0]
            if key in (final_hash,v42): continue
            if key==v41:
                result=bytearray(disk[pos:pos+n])
                for i in (598282,2320749):
                    result[i:i+27]=b'Porte-toi bien.'+bytes([127,3,2])*4
                if digest(result)!=v42: raise ValueError('Charly')
                changes.append((pos,result))
                continue
            if key==signhash:
                changes.append((pos,menus(disk[pos:pos+n])))
                continue
            if key==(signhash if name=="foresta" else updates[name][1]):
                if name=='forest_2nd':
                    changes.append((pos,corriger(disk[pos:pos+n])))
                    continue
                print(name, 'deja a jour')
                continue
            if name=="foresta" and key==updates[name][1]:
                result=apply_delta(disk[pos:pos+n],zlib.decompress((root/'signs.dat').read_bytes()),"raw",signhash)
                changes.append((pos,menus(result)))
                continue
            offset,length=variants[key]
            result=disk[pos:pos+n]
            if key not in (expected,title_hash,target_hash):
                result=apply_delta(result,patches[offset:offset+length],name,expected)
            if name=="foresta" and key!=target_hash:
                if key!=title_hash:
                    result=apply_delta(result,zlib.decompress(title),name,title_hash)
                result=apply_delta(result,zlib.decompress((root/'coeur.dat').read_bytes()),name,target_hash)
            old,new=updates[name]
            if digest(result)!=old:raise ValueError(name)
            result=apply_delta(result,zlib.decompress((root/(name+'.upd')).read_bytes()),"raw",new)
            if name=="foresta":
                result=apply_delta(result,zlib.decompress((root/'signs.dat').read_bytes()),"raw",signhash)
            if name=='foresta': result=menus(result)
            if name=='forest_2nd': result=corriger(result)
            changes.append((pos,result))
            print(name,'verifie')
        if not changes:
            print('Toutes les corrections sont deja presentes. Aucune copie necessaire.')
            return source
        if target.exists():
            raise FileExistsError('Deplacez le fichier de sortie deja present : '+str(target))
        if shutil.disk_usage(source.parent).free<len(disk):
            raise OSError('Espace libre insuffisant pour la copie.')
        print('Creation et verification de la copie...',flush=True)
        with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
            work=Path(tmp)/'copie.iso'
            with work.open('xb') as g:
                shutil.copyfileobj(f,g,2**20)
                for pos,data in changes:
                    g.seek(pos)
                    g.write(data)
            with work.open('rb') as g:
                if work.stat().st_size!=len(disk): raise IOError('Taille incorrecte')
                for pos,data in changes:
                    g.seek(pos)
                    if g.read(len(data))!=data: raise IOError('Erreur de copie')
            if target.exists(): raise FileExistsError(target)
            work.rename(target)
    print('ISO verifiee :',target)
    return target

if __name__=='__main__':
    try:
        if len(sys.argv)==2: path=sys.argv[1]
        else:
            from tkinter import Tk, filedialog
            window=Tk()
            window.withdraw()
            path=filedialog.askopenfilename(title='Choisir Animal Crossing USA ou FR',filetypes=[('ISO GameCube','*.iso')])
            window.destroy()
        if path: apply(Path(path).resolve())
    except Exception as error:
        print('Echec :',error)
        sys.exit(1)
