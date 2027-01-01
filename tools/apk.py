"""Packs the phone copy into an Android app. No Gradle: the same five tools it would call, one after the other. About a minute.
python tools/apk.py --game <phone copy> --tools <folder with the JDK, build-tools, android.jar and three.min.js> --key <folder for the signing key> --work <scratch folder> --out <file.apk> --version 1.0 --code 1
--code has to go up by one for every new version, or the phone refuses the update. The key has to stay the same too: lose it and nobody can update, they have to uninstall first and lose their run.
"""
import argparse, glob, hashlib, os, re, secrets, shutil, subprocess, sys, zipfile
p = argparse.ArgumentParser()
for a in ('game', 'tools', 'key', 'work', 'out'): p.add_argument('--' + a, required=True)
p.add_argument('--version', default='1.0'); p.add_argument('--code', type=int, default=1); p.add_argument('--stage', action='store_true', help='only put the game files together')
o = p.parse_args(); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); APP = os.path.join(ROOT, 'android')
def one(pattern):
    f = sorted(glob.glob(os.path.join(o.tools, pattern), recursive=True)); assert f, 'not found: ' + pattern; return f[-1]
def run(*c, **k):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, **k)
    if r.returncode: sys.exit('%s failed\n%s\n%s' % (os.path.basename(str(c[0])), r.stdout[-3000:], r.stderr[-3000:]))
    return r.stdout
# ---------- the game's files ----------
A = os.path.join(o.work, 'assets'); shutil.rmtree(A, ignore_errors=True)                      # a folder this script made
shutil.copytree(o.game, A, ignore=shutil.ignore_patterns('bars.js'))                            # never loaded
shutil.copy2(one('**/three.min.js'), os.path.join(A, 'three.min.js'))
def swap(f, old, new, rx=False):
    q = os.path.join(A, f); s = open(q, encoding='utf-8', newline='').read(); n = len(re.findall(old, s)) if rx else s.count(old); assert n == 1, '%s: %d times %s' % (f, n, old[:60])
    open(q, 'w', encoding='utf-8', newline='').write(re.sub(old, lambda m: new, s) if rx else s.replace(old, new))
swap('index.html', 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js', 'three.min.js')
swap('index.html', r'<meta name="claude:search"[^>]*>\n', '', True)
swap('boot.js', 'Check your internet and open it again.', 'Close it and open it again. If that does not help, update Android System WebView in the Play Store.')
files = sorted(os.path.relpath(os.path.join(d, f), A).replace('\\', '/') for d, _, fs in os.walk(A) for f in fs); wants = {'models/%s.js' % n for n in re.findall(r'"([\w]+)"', open(os.path.join(A, 'models/index.js')).read())}
assert wants <= set(files), sorted(wants - set(files))
print('game: %d files, %.1f MB' % (len(files), sum(os.path.getsize(os.path.join(A, f)) for f in files) / 1048576), flush=True)
if o.stage: sys.exit()
# ---------- the app around it ----------
java = os.path.dirname(one('**/bin/javac.exe')); BT = os.path.dirname(one('**/aapt2.exe')); JAR = one('**/android.jar'); env = dict(os.environ, JAVA_HOME=os.path.dirname(java), PATH=java + os.pathsep + os.environ['PATH']); B = os.path.join(o.work, 'build'); shutil.rmtree(B, ignore_errors=True); os.makedirs(B + '/classes')
run(BT + '/aapt2.exe', 'compile', '--dir', APP + '/res', '-o', B + '/res.zip')
run(BT + '/aapt2.exe', 'link', '-I', JAR, '--manifest', APP + '/AndroidManifest.xml', '--java', B + '/gen', '--min-sdk-version', 26, '--target-sdk-version', 35, '--version-code', o.code, '--version-name', o.version, '-o', B + '/bare.apk', B + '/res.zip')
run(java + '/javac.exe', '-encoding', 'UTF-8', '-source', 11, '-target', 11, '-nowarn', '-cp', JAR, '-d', B + '/classes', *glob.glob(APP + '/src/**/*.java', recursive=True), *glob.glob(B + '/gen/**/*.java', recursive=True))
run(java + '/java.exe', '-cp', BT + '/lib/d8.jar', 'com.android.tools.r8.D8', '--release', '--min-api', 26, '--lib', JAR, '--output', B, *glob.glob(B + '/classes/**/*.class', recursive=True))
with zipfile.ZipFile(B + '/bare.apk', 'a', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.write(B + '/classes.dex', 'classes.dex')
    for f in files: z.write(os.path.join(A, f), 'assets/' + f)
run(BT + '/zipalign.exe', '-f', '-P', 16, 4, B + '/bare.apk', B + '/level.apk')
# ---------- signing ----------
os.makedirs(o.key, exist_ok=True); ks, pw = os.path.join(o.key, 'elysium.jks'), os.path.join(o.key, 'password.txt')
if not os.path.exists(ks):
    open(pw, 'w').write(secrets.token_urlsafe(24)); run(java + '/keytool.exe', '-genkeypair', '-keystore', ks, '-storetype', 'PKCS12', '-storepass:file', pw, '-alias', 'elysium', '-keyalg', 'RSA', '-keysize', 4096, '-validity', 10950, '-dname', 'CN=Elysium or Bust'); print('made a new signing key in', o.key)
run(java + '/java.exe', '-jar', BT + '/lib/apksigner.jar', 'sign', '--ks', ks, '--ks-key-alias', 'elysium', '--ks-pass', 'file:' + pw, '--out', o.out, B + '/level.apk')
# ---------- is it all there ----------
print(run(java + '/java.exe', '-jar', BT + '/lib/apksigner.jar', 'verify', '-v', o.out).splitlines()[0]); run(BT + '/zipalign.exe', '-c', '-P', 16, 4, o.out)
with zipfile.ZipFile(o.out) as z:
    assert z.testzip() is None
    for f in files: assert hashlib.sha256(z.read('assets/' + f)).digest() == hashlib.sha256(open(os.path.join(A, f), 'rb').read()).digest(), f
print('\n'.join(l for l in run(BT + '/aapt2.exe', 'dump', 'badging', o.out).splitlines() if re.match('package|sdk|target|uses-perm|application-label:|launch', l))); print('ALLOK %s %.1f MB' % (o.out, os.path.getsize(o.out) / 1048576))