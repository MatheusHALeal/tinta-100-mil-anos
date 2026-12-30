"""Pinta as camadas da história (pinturas/*.webp) e guarda a posição de cada uma em pinturas/lugar.json. Precisa do Google Chrome. Uso: pinta.py [camadas]"""
import asyncio,base64,json,os,sys,tempfile,time
from playwright.async_api import async_playwright
A=os.path.dirname(os.path.abspath(__file__));S=os.path.join(A,'pinturas');J=os.path.join(S,'lugar.json')
async def m():
    h=open(A+'/pinta.html').read().replace('@@TERRA@@',open(A+'/../resultados/terra.path').read()).replace('@@LITORAL@@',open(A+'/../resultados/litoral.json').read()).replace('@@RECUO@@',open(A+'/../resultados/recuo.json').read()).replace('@@ACHADOS@@',open(A+'/../resultados/achados.json').read())
    with tempfile.TemporaryDirectory() as t:
        open(t+'/p.html','w').write(h)
        async with async_playwright() as p:
            b=await p.chromium.launch(channel='chrome',args=['--disable-gpu']);x=time.time()
            async def aba():
                g=await b.new_page();g.on('pageerror',lambda e:print('ERRO',e));await g.goto('file://'+t+'/p.html');return g
            P=[await aba() for _ in range(3)];N=sys.argv[1:] or await P[0].evaluate('nomes');L=json.load(open(J)) if os.path.exists(J) else {}
            async def lote(g,ns):
                for n in ns:
                    u,*r=await g.evaluate('n=>faz(n)',n);open(f'{S}/{n}.webp','wb').write(base64.b64decode(u.split(',')[1]));L[n]=[round(v,1) for v in r]
            await asyncio.gather(*(lote(g,N[i::3]) for i,g in enumerate(P)));await b.close();json.dump(L,open(J,'w'),indent=0);print(len(N),'camadas em',round(time.time()-x,1),'s')
asyncio.run(m())
