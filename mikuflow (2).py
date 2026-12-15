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

KOTLIN = r'''package com.music.bitchord.ui.player

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntOffset
import com.music.bitchord.data.model.Song
import com.music.bitchord.playback.PlaybackPosition
import com.music.bitchord.sharedui.resources.Res
import com.music.bitchord.sharedui.resources.miku_player
import org.jetbrains.compose.resources.painterResource

// Everything below is measured in the picture's own pixels (475 x 844) and
// scaled to the screen the same way the picture is (centre-crop), so each
// control lands on the icon the picture had there.
private const val IW = 475f
private const val IH = 844f
private val Ink = Color(0xFF1E1E2C)

private fun clock(ms: Long): String {
    val t = (ms / 1000).coerceAtLeast(0)
    return (t / 60).toString().padStart(2, '0') + ":" + (t % 60).toString().padStart(2, '0')
}

@Composable
internal fun MikuPlayerOverlay(
    song: Song,
    isPlaying: Boolean,
    position: PlaybackPosition,
    durationMs: Long,
    onPlayPause: () -> Unit,
    onPrevious: () -> Unit,
    onNext: () -> Unit,
    onSeekFraction: (Float) -> Unit,
    onOpenMenu: () -> Unit,
) {
    val density = LocalDensity.current
    val dp = density.density
    val topInset = WindowInsets.statusBars.getTop(density).toFloat()
    val seek by rememberUpdatedState(onSeekFraction)
    var dragging by remember { mutableStateOf<Float?>(null) }
    val noRipple = remember { MutableInteractionSource() }

    BoxWithConstraints(
        // Takes touches so the hidden original controls underneath can't be
        // hit, without consuming them, so swiping the player down still works.
        Modifier.fillMaxSize().pointerInput(Unit) {
            awaitPointerEventScope { while (true) awaitPointerEvent() }
        },
    ) {
        val w = constraints.maxWidth.toFloat()
        val h = constraints.maxHeight.toFloat()
        val s = maxOf(w / IW, h / IH)
        val ox = (w - IW * s) / 2f
        val oy = (h - IH * s) / 2f
        fun x(v: Float) = ox + v * s
        fun y(v: Float) = oy + v * s
        fun dpOf(px: Float) = with(density) { px.toDp() }

        val played = dragging
            ?: if (durationMs > 0) (position.positionMs.toFloat() / durationMs).coerceIn(0f, 1f) else 0f

        Image(
            painter = painterResource(Res.drawable.miku_player),
            contentDescription = null,
            modifier = Modifier.fillMaxSize(),
            alignment = Alignment.Center,
            contentScale = ContentScale.Crop,
        )

        Canvas(Modifier.fillMaxSize()) {
            // seek bar
            val tl = x(84f)
            val tr = x(408f)
            val ty = y(693.5f)
            val kx = tl + (tr - tl) * played
            drawLine(Ink.copy(alpha = 0.28f), Offset(tl, ty), Offset(tr, ty), 3f * s, StrokeCap.Round)
            drawLine(Ink, Offset(tl, ty), Offset(kx, ty), 3.4f * s, StrokeCap.Round)
            drawCircle(Color(0xFFB9B9C6), 6f * s, Offset(kx, ty))
            drawCircle(Ink, 6f * s, Offset(kx, ty), style = Stroke(1.4f * s))

            // play / pause
            val c = Offset(x(244f), y(661f))
            drawCircle(Ink, 24f * s, c)
            if (isPlaying) {
                drawRoundRect(Color.White, Offset(c.x - 7f * s, c.y - 8f * s), Size(4.6f * s, 16f * s), CornerRadius(2f * s))
                drawRoundRect(Color.White, Offset(c.x + 2.4f * s, c.y - 8f * s), Size(4.6f * s, 16f * s), CornerRadius(2f * s))
            } else {
                val tri = Path().apply {
                    moveTo(c.x - 5f * s, c.y - 9f * s)
                    lineTo(c.x + 9f * s, c.y)
                    lineTo(c.x - 5f * s, c.y + 9f * s)
                    close()
                }
                drawPath(tri, Color.White)
            }

            // previous / next
            for (d in listOf(-1f, 1f)) {
                val cx = x(244f + d * 62f)
                val cy = y(661f)
                val tri = Path().apply {
                    moveTo(cx - d * 8f * s, cy - 9f * s)
                    lineTo(cx + d * 5f * s, cy)
                    lineTo(cx - d * 8f * s, cy + 9f * s)
                    close()
                }
                drawPath(tri, Ink)
                drawLine(Ink, Offset(cx + d * 8f * s, cy - 9f * s), Offset(cx + d * 8f * s, cy + 9f * s), 3f * s, StrokeCap.Round)
            }

            // menu dots, top right, clear of the status bar
            val mx = w - 30f * dp
            val my = topInset + 26f * dp
            for (i in -1..1) drawCircle(Ink, 2.3f * dp, Offset(mx + i * 8f * dp, my))
        }

        @Composable
        fun Label(text: String, cx: Float, cy: Float, wU: Float, sizeU: Float, color: Color, bold: Boolean = false) {
            val hPx = sizeU * 2.2f * s
            Box(
                Modifier
                    .offset { IntOffset(x(cx - wU / 2f).toInt(), (y(cy) - hPx / 2f).toInt()) }
                    .width(dpOf(wU * s))
                    .height(dpOf(hPx)),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = text,
                    color = color,
                    fontSize = with(density) { (sizeU * s).toSp() },
                    fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal,
                    textAlign = TextAlign.Center,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }

        Label(clock((durationMs * played).toLong()), 62f, 693.5f, 40f, 9.5f, Ink.copy(alpha = 0.55f))
        Label(clock(durationMs), 432f, 693.5f, 40f, 9.5f, Ink.copy(alpha = 0.55f))
        Label(song.title, 244f, 721f, 330f, 14f, Ink, bold = true)
        Label(song.artist, 244f, 743f, 330f, 11f, Ink.copy(alpha = 0.6f))

        @Composable
        fun Hit(cx: Float, cy: Float, sizeU: Float, onClick: () -> Unit) {
            val sz = sizeU * s
            Box(
                Modifier
                    .offset { IntOffset((x(cx) - sz / 2f).toInt(), (y(cy) - sz / 2f).toInt()) }
                    .width(dpOf(sz))
                    .height(dpOf(sz))
                    .clickable(interactionSource = noRipple, indication = null, onClick = onClick),
            )
        }
        Hit(244f, 661f, 56f, onPlayPause)
        Hit(244f - 62f, 661f, 44f, onPrevious)
        Hit(244f + 62f, 661f, 44f, onNext)
        Box(
            Modifier
                .offset { IntOffset((mx0(w, dp) - 24f * dp).toInt(), (topInset + 26f * dp - 24f * dp).toInt()) }
                .width(dpOf(48f * dp))
                .height(dpOf(48f * dp))
                .clickable(interactionSource = noRipple, indication = null, onClick = onOpenMenu),
        )

        // seek: tap or drag anywhere along the bar
        val barWidth = (408f - 84f) * s
        val barHit = 44f * dp
        Box(
            Modifier
                .offset { IntOffset(x(84f).toInt(), (y(693.5f) - barHit / 2f).toInt()) }
                .width(dpOf(barWidth))
                .height(dpOf(barHit))
                .pointerInput(Unit) {
                    detectTapGestures { o -> seek((o.x / size.width).coerceIn(0f, 1f)) }
                }
                .pointerInput(Unit) {
                    detectHorizontalDragGestures(
                        onDragStart = { o -> dragging = (o.x / size.width).coerceIn(0f, 1f) },
                        onDragEnd = { dragging?.let { seek(it) }; dragging = null },
                        onDragCancel = { dragging = null },
                    ) { change, _ ->
                        dragging = (change.position.x / size.width).coerceIn(0f, 1f)
                        change.consume()
                    }
                },
        )
    }
}

private fun mx0(w: Float, dp: Float) = w - 30f * dp
'''

# ---- player screen (optional): miku_player.jpg next to this script ----
# The picture is the whole player; real play/pause, skip, seek bar, times and
# title are drawn exactly where the picture's own icons were.
for ext in ('jpg','jpeg','png','webp'):
    pic=R/f'miku_player.{ext}'
    if pic.exists():
        d=R/'sharedUi/src/commonMain/composeResources/drawable'; d.mkdir(parents=True,exist_ok=True)
        shutil.copy(pic,d/f'miku_player.{"jpg" if ext=="jpeg" else ext}')
        (R/'sharedUi/src/jvmSharedMain/kotlin/com/music/bitchord/ui/player/MikuPlayerOverlay.kt').write_text(KOTLIN)
        np_=R/'sharedUi/src/jvmSharedMain/kotlin/com/music/bitchord/ui/player/NowPlayingScreen.kt'
        src=np_.read_text()
        a=src.index('val legacyMeshBackdrop')
        b=src.rindex('.onSizeChanged { playerBounds = it }',0,a)
        o=src.rindex('Box(',0,b)
        def blank(t):
            return ''.join((' '*len(l.rstrip('\n'))+'\n' if l.lstrip().startswith('//') else l) for l in t.splitlines(True))
        code=blank(src[o:])
        i=code.index('(')
        depth=0
        for j in range(i,len(code)):
            if code[j]=='(': depth+=1
            elif code[j]==')':
                depth-=1
                if depth==0: break
        k=code.index('{',j)
        depth=0
        for e in range(k,len(code)):
            if code[e]=='{': depth+=1
            elif code[e]=='}':
                depth-=1
                if depth==0: break
        end=o+e
        src=src[:end]+"""
                MikuPlayerOverlay(
                    song = song,
                    isPlaying = isPlaying,
                    position = position,
                    durationMs = durationMs,
                    onPlayPause = onPlayPause,
                    onPrevious = onPrevious,
                    onNext = onNext,
                    onSeekFraction = onSeekFraction,
                    onOpenMenu = onOpenMenu,
                )
            """+src[end:]
        src=src.replace('StatusBarIcons(dark = false)','StatusBarIcons(dark = true)',1)
        np_.write_text(src)
        print('player picture added')
        break
