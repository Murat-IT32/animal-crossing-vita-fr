def corriger(data):
    buf=bytearray(data)
    def replace(i,end,start,lines,style=b''):
        if not buf[i:end].startswith(start):
            raise ValueError('Dialogue inattendu a '+str(i))
        sep=b'\xcd'+style
        raw=sep.join(lines)
        extra=end-i-len(raw)
        if extra<0: raise ValueError('Dialogue trop long')
        # Fill spare bytes with short pauses at punctuation and trailing spaces.
        parts=raw.split(b'\x7f\x03\x06')
        for k in range(extra//3):
            idx=k%(len(parts)-1)
            parts[idx]+=b'\x7f\x03\x02'
        result=b'\x7f\x03\x06'.join(parts)+b' '*(extra%3)
        if len(result)!=end-i: raise ValueError('Longueur')
        buf[i:end]=result
    old=b'\x7fZ\x14Je ne vois pas comment je pourrais vendre\xcd\x7fZ\x14`a dans mon magasin'
    new=old.replace(b'\x7fZ\x14',b'\x7fZ\x20').replace(b'comment je',b'comment\xcdje')
    if buf[795949:795949+len(old)]!=old: raise ValueError('Tom Nook')
    buf[795949:795949+len(old)]=new
    for i,end,style in [(593256,593423,b''),(2315669,2315854,b'\x7fR\x84')]:
        replace(i,end,b'Tu veux savoir son nom?',[
            b'Tu veux savoir son nom ?\x7f\x03\x06 Pourquoi ?\x7f\x03\x06',
            b'... Oh.\x7f\x03\x06 C\'est "\x7f\x1a"...\x7f\x03\x06 Hum, Ouais.\x7f\x03\x06',
            b"C'est `a, aujourd'hui.\x7f\x03\x06 Alors,",
            b'tu peux lui donner un coup de main ?'],style)
    for i,end,style in [(597476,597605,b''),(2319877,2320012,b'\x7fR\x84')]:
        replace(i,end,b'Alors, quoi de neuf?',[
            b'Alors, quoi de neuf ?\x7f\x03\x06',
            b'Tu fais toujours de bonnes affaires ?\x7f\x03\x06',
            b'...\x7f\x03\x06 Hein...\x7f\x03\x06 Ouais...\x7f\x03\x06 Ouais ?\x7f\x03\x06 Super!'.replace(b'Super!',b'Super !')],style)
    old=b'Porte-toi bien...\x7f\x03\x08 Salut!'
    new=b'Porte-toi bien.'+b'\x7f\x03\x02'*4
    for pos in (598282,2320749):
        if len(old)!=len(new) or buf[pos:pos+len(old)]!=old:
            raise ValueError('Fin de conversation de Charly inattendue')
        buf[pos:pos+len(old)]=new
    return buf
