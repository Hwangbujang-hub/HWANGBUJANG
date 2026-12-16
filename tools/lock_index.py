"""자료실 첫 화면(index.html) 비밀번호 잠금 도구.

사용법
  잠그기:  python3 tools/lock_index.py lock  <평문 index 파일> <비밀번호>   -> index.html 을 잠금본으로 씀
  풀어보기: python3 tools/lock_index.py unlock <비밀번호> [<출력 파일>]       -> 현재 index.html 의 평문을 꺼냄
첫 화면 내용을 고칠 때는 unlock 으로 평문을 꺼내 고친 뒤 lock 으로 다시 잠근다.
평문(gzip) -> AES-256-GCM, 키는 PBKDF2-SHA256(600,000회)로 비밀번호에서 만든다.
"""
import sys, os, gzip, base64, json, re
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

IT = 600000
HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, '..', 'index.html')

def key(pw, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=IT).derive(pw.encode())

TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>황부장 대입 상담 자료실</title>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
:root{--paper:oklch(99.5% 0.003 100);--paper-2:oklch(97% 0.004 100);--ink:oklch(16% 0 0);--muted:oklch(44% 0 0);--rule:oklch(89% 0.004 100);
--accent:oklch(50% 0.095 188);--accent-ink:oklch(99.5% 0.003 100);--err:oklch(52% 0.16 28);
--font:"Pretendard Variable","Pretendard","Apple SD Gothic Neo","Malgun Gothic",sans-serif;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--paper:oklch(17% 0.004 100);--paper-2:oklch(21% 0.005 100);--ink:oklch(94% 0.003 100);--muted:oklch(72% 0.004 100);
--rule:oklch(32% 0.006 100);--accent:oklch(74% 0.09 188);--accent-ink:oklch(17% 0.004 100);--err:oklch(72% 0.13 28);color-scheme:dark}}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{background:var(--paper);color:var(--ink);font:16px/1.6 var(--font);word-break:keep-all;display:flex;align-items:center;justify-content:center;padding:20px}
.card{width:100%;max-width:380px;background:var(--paper-2);border:1px solid var(--rule);border-radius:12px;padding:30px 26px 24px;display:grid;gap:14px}
h1{margin:0;font-size:22px;font-weight:700;letter-spacing:-.02em}
p{margin:0;color:var(--muted);font-size:14px}
.row{display:flex;gap:8px}
input{flex:1;min-width:0;font:inherit;font-size:17px;letter-spacing:.2em;color:inherit;padding:9px 12px;border:1px solid var(--rule);border-radius:8px;background:var(--paper)}
input:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button{font:inherit;font-weight:600;padding:9px 16px;border-radius:8px;border:1px solid var(--accent);background:var(--accent);color:var(--accent-ink);cursor:pointer;white-space:nowrap}
button[disabled]{opacity:.6;cursor:wait}
.msg{font-size:14px;min-height:1.4em;color:var(--muted)}
.msg.err{color:var(--err)}
</style>
</head>
<body>
<!-- 첫 화면 내용은 비밀번호로 암호화되어 있습니다. 고칠 때는 tools/lock_index.py 를 쓰세요. -->
<form class="card" id="f" autocomplete="off">
  <h1>황부장 대입 상담 자료실</h1>
  <p>비밀번호를 입력하세요.</p>
  <div class="row"><input type="password" id="pw" inputmode="numeric" aria-label="비밀번호" autocomplete="off" required autofocus><button id="go" type="submit">들어가기</button></div>
  <div class="msg" id="msg" role="alert"></div>
</form>
<script>
const D=__META__;
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function open_(pw){
  const enc=new TextEncoder();
  const base=await crypto.subtle.importKey('raw',enc.encode(pw),'PBKDF2',false,['deriveKey']);
  const key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b64(D.salt),iterations:D.it,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt']);
  const ct=b64(document.getElementById('ct').textContent.trim());
  const gz=await crypto.subtle.decrypt({name:'AES-GCM',iv:b64(D.iv)},key,ct);
  return await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
}
const SK='jaryosil.unlock';
const f=document.getElementById('f'),msg=document.getElementById('msg'),go=document.getElementById('go'),pw=document.getElementById('pw');
function show(html){document.open();document.write(html);document.close();}
async function tryOpen(v,remember){
  go.disabled=true;msg.className='msg';msg.textContent='여는 중입니다…';
  try{const html=await open_(v);if(remember){try{sessionStorage.setItem(SK,v)}catch(_){}}show(html);return true}
  catch(err){try{sessionStorage.removeItem(SK)}catch(_){}go.disabled=false;msg.textContent='';return false}
}
if(!window.crypto||!crypto.subtle||typeof DecompressionStream==='undefined'){msg.className='msg err';msg.textContent='이 브라우저에서는 열 수 없습니다. 크롬, 엣지, 사파리 최신 버전으로 열어 주세요.';go.disabled=true}
else{let saved=null;try{saved=sessionStorage.getItem(SK)}catch(_){}
  if(saved)tryOpen(saved,false);}
f.addEventListener('submit',async e=>{e.preventDefault();const v=pw.value.trim();if(!v)return;
  if(!(await tryOpen(v,true))){msg.className='msg err';msg.textContent='비밀번호가 맞지 않습니다.';pw.value='';pw.focus()}});
setTimeout(()=>pw.focus(),0);
</script>
<script type="text/plain" id="ct">__CT__</script>
</body>
</html>
'''

def lock(plain_path, pw):
    plain = open(plain_path, 'rb').read()
    salt, iv = os.urandom(16), os.urandom(12)
    ct = AESGCM(key(pw, salt)).encrypt(iv, gzip.compress(plain, 9), None)
    meta = json.dumps({'salt': base64.b64encode(salt).decode(), 'iv': base64.b64encode(iv).decode(), 'it': IT})
    out = TEMPLATE.replace('__META__', meta).replace('__CT__', base64.b64encode(ct).decode())
    open(INDEX, 'w', encoding='utf-8').write(out)

def unlock(pw, out_path=None):
    s = open(INDEX, encoding='utf-8').read()
    meta = json.loads(re.search(r'const D=(\{.*?\});', s).group(1))
    ct = base64.b64decode(re.search(r'<script type="text/plain" id="ct">([^<]*)</script>', s).group(1).strip())
    plain = gzip.decompress(AESGCM(key(pw, base64.b64decode(meta['salt']))).decrypt(base64.b64decode(meta['iv']), ct, None))
    if out_path: open(out_path, 'wb').write(plain)
    return plain

if __name__ == '__main__':
    if sys.argv[1] == 'lock': lock(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'unlock': unlock(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '/dev/stdout')
