import re,pathlib
R=pathlib.Path('.')
def sub(f,a,b,n=0,regex=False):
    p=R/f; s=p.read_text()
    new=re.sub(a,b,s,count=n) if regex else s.replace(a,b)
    assert new!=s,(f,a); p.write_text(new)
# name
for p in list(R.glob('app/src/main/res/values*/strings.xml'))+list(R.glob('sharedUi/src/commonMain/composeResources/values*/strings.xml')):
    out=[l if any(k in l for k in ('saved_to_bitchord_folder','official_server','Music/BitChord','tester_code')) else l.replace('BitChord','MikuFlow') for l in p.read_text().split('\n')]
    p.write_text('\n'.join(out))
g='app/build.gradle.kts'
sub(g,'"BitChord Dev"','"MikuFlow Dev"'); sub(g,'applicationId = "com.music.bitchord"','applicationId = "com.mikuflow.app"'); sub(g,'applicationId = "com.dev.bitchord"','applicationId = "com.mikuflow.app.dev"')
sub('app/src/dev/AndroidManifest.xml','BitChord Dev','MikuFlow Dev')
sub('app/src/main/java/com/music/bitchord/ui/player/LyricsShareCard.kt','BRAND = "BitChord"','BRAND = "MikuFlow"')
# theme
t='app/src/main/java/com/music/bitchord/ui/theme/Theme.kt'
s=(R/t).read_text()
def scheme(name,fn,vals):
    return f"private val {name} = {fn}(\n"+''.join(f"    {k} = Color(0xFF{v}),\n" for k,v in vals.items())+")"
keys="primary onPrimary background onBackground surface onSurface surfaceVariant onSurfaceVariant outline".split()
dark=scheme('DarkColors','darkColorScheme',dict(zip(keys,"39E6DA 00201E 041316 E9FFFD 08202A E9FFFD 103540 8FC9CC 1D515C".split())))
light=scheme('LightColors','lightColorScheme',dict(zip(keys,"007C80 FFFFFF F0FEFF 052528 E0F8FA 052528 D0F1F3 3F6D72 A9DDE0".split())))
s,a=re.subn(r'private val DarkColors = darkColorScheme\(.*?\n\)',dark,s,flags=re.S)
s,b=re.subn(r'private val LightColors = lightColorScheme\(.*?\n\)',light,s,flags=re.S)
assert a==b==1
s=s.replace('0xFFFA2D48','0xFFF0468F'); (R/t).write_text(s)
sub('app/src/main/java/com/music/bitchord/ui/replay/ReplayPoster.kt','0xFFFA2D48','0xFFF0468F')
c='app/src/main/res/values/colors.xml'; sub(c,'#FFFA233B','#FF00A7AD'); sub(c,'#FFFB5C74','#FF39E6DA')
for f in R.glob('app/src/*/res/values*/themes.xml'):
    f.write_text(f.read_text().replace('@android:color/black','#FF041316'))
pal=['39E6DA 0099C6 7DF9E9 083A5C','00C9B7 1479D1 9BFFF2 0B2F4A','22D3EE 0F766E F0468F 062C3A','5EEAD4 0EA5E9 0891B2 123B66']
def repal(f):
    i=[0]
    def r(m):
        cs=pal[i[0]%4].split(); i[0]+=1
        return 'MeshPalette(listOf('+', '.join(f'Color(0xFF{x})' for x in cs)+'))'
    p=R/f; s,n=re.subn(r'MeshPalette\(listOf\((?:Color\(0x[0-9A-F]{8}\)(?:, )?){4}\)\)',r,p.read_text()); p.write_text(s); print(f,n)
repal('app/src/main/java/com/music/bitchord/ui/onboarding/OnboardingScreen.kt')
repal('sharedUi/src/jvmSharedMain/kotlin/com/music/bitchord/ui/player/MeshGradient.kt')
# icon: original splash + note
bg='app/src/main/res/drawable/ic_launcher_background.xml'; sub(bg,'#FB5C74','#5FF5E6'); sub(bg,'#FA233B','#0077A8')
(R/'app/src/main/res/drawable/ic_launcher_foreground.xml').write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#FFFFFFFF" android:pathData="M47,34 L75,28 L75,66 A9,8 0 1 1 69,58.5 L69,42 L53,45.5 L53,73 A9,8 0 1 1 47,65.5 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="3" android:strokeLineCap="round"
        android:pathData="M24,60 C29,50 34,70 41,58 M68,80 C74,76 78,82 84,74"/>
    <path android:fillColor="#FFF0468F" android:pathData="M32,31 a4,4 0 1 0 0.1,0 Z M80,48 a3,3 0 1 0 0.1,0 Z"/>
</vector>
''')
# the built-in updater would offer the original app, so turn it off
sub('app/src/main/java/com/music/bitchord/data/AppUpdateChecker.kt','https://api.github.com/repos/kushagrasinghx/BitChord/releases/latest','https://updates.invalid/')
print('MikuFlow changes applied')

# ---- your own pictures (both optional), placed next to this script ----
import shutil
def art(name):
    for ext in ('jpg','jpeg','png','webp'):
        src=R/f'{name}.{ext}'
        if src.exists():
            d=R/'app/src/main/res/drawable-nodpi'; d.mkdir(exist_ok=True)
            shutil.copy(src,d/f'{name}.{"jpg" if ext=="jpeg" else ext}')
            return True
    return False
if art('miku_icon'):
    (R/'app/src/main/res/drawable/ic_launcher_background.xml').write_text(
        '<bitmap xmlns:android="http://schemas.android.com/apk/res/android" android:src="@drawable/miku_icon" android:gravity="fill"/>\n')
    for n in ('ic_launcher','ic_launcher_round'):
        sub(f'app/src/main/res/mipmap-anydpi/{n}.xml','<foreground android:drawable="@drawable/ic_launcher_foreground" />','<foreground android:drawable="@android:color/transparent" />')
    print('icon picture added')
if art('miku_bg'):
    sub(t,'        content = content,\n    )','''        content = {
            androidx.compose.foundation.layout.Box(propagateMinConstraints = true) {
                content()
                // drawn faintly on top, because every screen paints its own background
                androidx.compose.foundation.Image(
                    painter = androidx.compose.ui.res.painterResource(R.drawable.miku_bg),
                    contentDescription = null,
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                    alpha = 0.12f,
                    modifier = androidx.compose.ui.Modifier.matchParentSize(),
                )
            }
        },
    )''')
    print('background picture added')
