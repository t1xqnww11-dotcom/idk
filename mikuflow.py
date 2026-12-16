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
</vector>''')

# the built-in updater would offer the original app, so turn it off
sub('app/src/main/java/com/music/bitchord/data/AppUpdateChecker.kt','https://api.github.com/repos/kushagrasinghx/BitChord/releases/latest','https://updates.invalid/')
print('MikuFlow changes applied')

# ---- your own pictures (all optional), placed next to this script ----
import shutil
def art(name):
    for ext in ('jpg','jpeg','png','webp'):
        src=R/f'{name}.{ext}'
        if src.exists():
            d=R/'app/src/main/res/drawable-nodpi'; d.mkdir(exist_ok=True)
            out_ext='jpg' if ext=='jpeg' else ext
            shutil.copy(src,d/f'{name}.{out_ext}')
            return src, out_ext
    return None

icon_art = art('miku_icon')
if icon_art:
    src_icon, ext_icon = icon_art
    (R/'app/src/main/res/drawable/ic_launcher_background.xml').write_text(
        '<bitmap xmlns:android="http://schemas.android.com/apk/res/android" android:src="@drawable/miku_icon" android:gravity="fill"/>\n')
    for n in ('ic_launcher','ic_launcher_round'):
        sub(f'app/src/main/res/mipmap-anydpi/{n}.xml','<foreground android:drawable="@drawable/ic_launcher_foreground" />','<foreground android:drawable="@android:color/transparent" />')
    # Also replace the BitChord wordmark on the main Home screen with the circular Miku logo
    shared_dr = R/'sharedUi/src/commonMain/composeResources/drawable'; shared_dr.mkdir(parents=True, exist_ok=True)
    shutil.copy(src_icon, shared_dr/f'miku_home_logo.{ext_icon}')
    home='sharedUi/src/jvmSharedMain/kotlin/com/music/bitchord/ui/screens/HomeScreen.kt'
    sub(home, 'import androidx.compose.ui.draw.clip', 'import androidx.compose.ui.draw.clip\nimport androidx.compose.ui.graphics.graphicsLayer')
    sub(home, '''            Icon(
                painter = painterResource(Res.drawable.ic_logo),
                contentDescription = null,
                tint = MaterialTheme.colorScheme.onBackground,
                modifier = Modifier
                    .height(logoHeight)
                    .aspectRatio(LOGO_ASPECT),
            )''', '''            Image(
                painter = painterResource(Res.drawable.miku_home_logo),
                contentDescription = null,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .size(logoHeight)
                    .clip(CircleShape)
                    .graphicsLayer {
                        scaleX = 1.30f
                        scaleY = 1.30f
                    },
            )''')
    print('icon picture and home logo added')

if art('miku_pfp'):
    # Replace Google profile picture in the top bar and settings with the CD Miku icon
    tb='app/src/main/java/com/music/bitchord/ui/components/FrostedTopBar.kt'
    sub(tb, '''        val photo = account?.thumbnailUrl
        if (photo != null) {
            AsyncImage(
                model = photo,
                contentDescription = stringResource(R.string.switch_account),
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .size(AVATAR_SIZE)
                    .clip(CircleShape)
                    .thumbnailBorder(CircleShape),
            )
        } else {
            Box(
                modifier = Modifier
                    .size(AVATAR_SIZE)
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.surfaceVariant)
                    .thumbnailBorder(CircleShape),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    Icons.Rounded.Person,
                    contentDescription = stringResource(R.string.switch_account),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.size(18.dp),
                )
            }
        }''', '''        androidx.compose.foundation.Image(
            painter = androidx.compose.ui.res.painterResource(R.drawable.miku_pfp),
            contentDescription = stringResource(R.string.switch_account),
            contentScale = ContentScale.Crop,
            modifier = Modifier
                .size(AVATAR_SIZE)
                .clip(CircleShape)
                .graphicsLayer {
                    scaleX = 1.08f
                    scaleY = 1.08f
                }
                .thumbnailBorder(CircleShape),
        )''')
    ss='app/src/main/java/com/music/bitchord/ui/screens/SettingsSheet.kt'
    sub(ss, 'import androidx.compose.ui.draw.clip', 'import androidx.compose.ui.draw.clip\nimport androidx.compose.ui.graphics.graphicsLayer')
    sub(ss, '''                    val avatarUrl = account?.thumbnailUrl?.takeIf { signedIn }
                    SettingsRow(
                        icon = SfIcons.Person,
                        iconContent = avatarUrl?.let { url ->
                            {
                                AsyncImage(
                                    model = url,
                                    contentDescription = null,
                                    contentScale = ContentScale.Crop,
                                    modifier = Modifier.size(ICON_SIZE).clip(CircleShape),
                                )
                            }
                        },''', '''                    SettingsRow(
                        icon = SfIcons.Person,
                        iconContent = {
                            Image(
                                painter = painterResource(R.drawable.miku_pfp),
                                contentDescription = null,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier
                                    .size(ICON_SIZE)
                                    .clip(CircleShape)
                                    .graphicsLayer {
                                        scaleX = 1.08f
                                        scaleY = 1.08f
                                    },
                            )
                        },''')
    sub(ss, '''        if (account?.thumbnailUrl != null) {
            AsyncImage(
                model = account.thumbnailUrl,
                contentDescription = null,
                contentScale = ContentScale.Crop,
                modifier = Modifier.size(52.dp).clip(CircleShape).thumbnailBorder(CircleShape),
            )
        } else {
            Box(
                modifier = Modifier
                    .size(52.dp)
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.outline),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    SfIcons.Person,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }''', '''        Image(
            painter = painterResource(R.drawable.miku_pfp),
            contentDescription = null,
            contentScale = ContentScale.Crop,
            modifier = Modifier
                .size(52.dp)
                .clip(CircleShape)
                .graphicsLayer {
                    scaleX = 1.08f
                    scaleY = 1.08f
                }
                .thumbnailBorder(CircleShape),
        )''')
    print('profile picture added')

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

KOTLIN_SHARED = r'''package com.music.bitchord.ui.player

import androidx.compose.animation.Crossfade
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shadow
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil3.compose.AsyncImage
import com.music.bitchord.data.model.Song
import com.music.bitchord.ui.icons.BitChordIcons

private val TextShadow = TextStyle(shadow = Shadow(Color(0x88061B52), Offset(0f, 2f), 8f))

/** Soft deep-blue fade at the foot, plus a more opaque veil when lyrics are open. */
@Composable
internal fun MikuScrim(lyricsOpen: Boolean = false) {
    val lyricsDim by animateFloatAsState(
        targetValue = if (lyricsOpen) 0.74f else 0f,
        animationSpec = tween(durationMillis = 360, easing = FastOutSlowInEasing),
        label = "mikuLyricsDim",
    )
    Box(
        Modifier.fillMaxSize().background(
            Brush.verticalGradient(
                0f to Color.Transparent,
                0.52f to Color.Transparent,
                1f to Color(0xCC061B52),
            ),
        ),
    )
    if (lyricsDim > 0f) {
        Box(
            Modifier
                .fillMaxSize()
                .background(Color(0xFF061B52).copy(alpha = lyricsDim)),
        )
    }
}

/** Small rounded song cover icon tucked into the top-left blue space. */
@Composable
internal fun MikuTopCoverIcon(
    coverUrl: String?,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val shape = RoundedCornerShape(10.dp)
    Box(
        modifier = modifier
            .size(46.dp)
            .shadow(6.dp, shape, clip = false)
            .clip(shape)
            .background(Color(0x66061B52))
            .border(1.dp, Color.White.copy(alpha = 0.28f), shape)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Icon(
            imageVector = BitChordIcons.MusicNote,
            contentDescription = null,
            tint = Color.White.copy(alpha = 0.55f),
            modifier = Modifier.size(20.dp),
        )
        if (!coverUrl.isNullOrBlank()) {
            AsyncImage(
                model = coverUrl,
                contentDescription = null,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        }
    }
}

/** Small top-left cover icon (opens queue) plus the playing song text in the bottom-right blue space. */
@Composable
internal fun MikuTrackText(
    song: Song,
    originText: String?,
    onOriginClick: () -> Unit,
    coverUrl: String?,
    onCoverClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Box(modifier) {
        MikuTopCoverIcon(
            coverUrl = coverUrl,
            onClick = onCoverClick,
            modifier = Modifier
                .align(Alignment.TopStart)
                .offset(x = (-12).dp)
                .padding(top = 2.dp),
        )
        Box(
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .fillMaxWidth(0.68f)
                .padding(bottom = 6.dp),
            contentAlignment = Alignment.BottomEnd,
        ) {
            Crossfade(targetState = song.title + "\u0000" + song.artist, label = "mikuTrackText") { key ->
                val title = key.substringBefore('\u0000')
                val artist = key.substringAfter('\u0000')
                Column(
                    horizontalAlignment = Alignment.End,
                ) {
                    if (!originText.isNullOrBlank()) {
                        Text(
                            text = originText,
                            style = TextShadow,
                            color = Color.White.copy(alpha = 0.78f),
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Medium,
                            textAlign = TextAlign.End,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier
                                .clickable(onClick = onOriginClick)
                                .padding(bottom = 2.dp),
                        )
                    }
                    Text(
                        text = title,
                        style = TextShadow,
                        color = Color.White,
                        fontSize = 25.sp,
                        lineHeight = 27.sp,
                        fontWeight = FontWeight.Bold,
                        textAlign = TextAlign.End,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = artist,
                        style = TextShadow,
                        color = Color.White.copy(alpha = 0.88f),
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        textAlign = TextAlign.End,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.padding(top = 2.dp),
                    )
                }
            }
        }
    }
}
'''

KOTLIN_ANDROID = r'''package com.music.bitchord.ui.player

import android.view.TextureView
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.requiredSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.media3.common.MediaItem
import androidx.media3.common.Player
import androidx.media3.common.util.UnstableApi
import androidx.media3.datasource.RawResourceDataSource
import androidx.media3.exoplayer.ExoPlayer
import com.music.bitchord.R

private const val VIDEO_W = 720f
private const val VIDEO_H = 1280f

/** A silent, looping clip filling the screen (centre-cropped), shipped inside the app. */
@OptIn(UnstableApi::class)
@Composable
internal fun MikuLoopBackdrop(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val density = LocalDensity.current
    val player = remember(context) {
        ExoPlayer.Builder(context.applicationContext).build().apply {
            volume = 0f
            repeatMode = Player.REPEAT_MODE_ALL
            setMediaItem(MediaItem.fromUri(RawResourceDataSource.buildRawResourceUri(R.raw.miku_loop)))
            prepare()
            playWhenReady = true
        }
    }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(lifecycle, player) {
        // Stop decoding while the app is off screen.
        val observer = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_START -> player.play()
                Lifecycle.Event.ON_STOP -> player.pause()
                else -> Unit
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            player.release()
        }
    }
    BoxWithConstraints(modifier.clipToBounds()) {
        val w = constraints.maxWidth.toFloat()
        val h = constraints.maxHeight.toFloat()
        val scale = maxOf(w / VIDEO_W, h / VIDEO_H)
        AndroidView(
            factory = { ctx -> TextureView(ctx).also { player.setVideoTextureView(it) } },
            modifier = Modifier
                .align(Alignment.Center)
                .requiredSize(
                    with(density) { (VIDEO_W * scale).toDp() },
                    with(density) { (VIDEO_H * scale).toDp() },
                ),
        )
    }
}
'''

# ---- animated player (optional): miku_loop.mp4 next to this script ----
# The clip plays behind the player and (more opaquely) behind lyrics.
# A small cover icon sits top left (opens queue); bottom 3-lines opens menu.
if (R/'miku_loop.mp4').exists():
    raw=R/'app/src/main/res/raw'; raw.mkdir(exist_ok=True)
    shutil.copy(R/'miku_loop.mp4',raw/'miku_loop.mp4')
    pl='sharedUi/src/jvmSharedMain/kotlin/com/music/bitchord/ui/player/'
    (R/pl/'MikuPlayerStyle.kt').write_text(KOTLIN_SHARED)
    (R/'app/src/main/java/com/music/bitchord/ui/player/MikuLoopBackdrop.kt').write_text(KOTLIN_ANDROID)

    # host hook: phones play the clip, anything else draws nothing
    sub(pl+'PlayerHost.kt','    /** The looping clip over the cover,','    @Composable\n    fun MikuBackdrop(modifier: Modifier) = Unit\n\n    /** The looping clip over the cover,')
    sub('app/src/main/java/com/music/bitchord/ui/player/AndroidPlayerHost.kt','    @Composable\n    override fun CanvasVideo(','    @Composable\n    override fun MikuBackdrop(modifier: Modifier) = MikuLoopBackdrop(modifier)\n\n    @Composable\n    override fun CanvasVideo(')

    np_=R/pl/'NowPlayingScreen.kt'
    src=np_.read_text()
    def blank(t):
        return ''.join((' '*len(l.rstrip('\n'))+'\n' if l.lstrip().startswith('//') else l) for l in t.splitlines(True))
    def close_of(code,open_ch,close_ch,start):
        depth=0
        for j in range(start,len(code)):
            if code[j]==open_ch: depth+=1
            elif code[j]==close_ch:
                depth-=1
                if depth==0: return j
    def sub_once(a, b):
        global src
        assert a in src, ('missing:', a)
        src = src.replace(a, b, 1)

    # 1) swap bottom 3-lines (Queue button) to open the song menu when not already in queue
    sub_once(
        '''            onToggleLyrics = toggleLyrics,
            onToggleQueue = toggleQueue,
            onOpenOutput = openAudioOutput,''',
        '''            onToggleLyrics = toggleLyrics,
            onToggleQueue = { if (queueOpen) toggleQueue() else onOpenMenu() },
            onOpenOutput = openAudioOutput,''',
    )

    # 2) the clip goes right after fullArtworkBlurContent (so blurred artwork never hides it when lyrics open)
    a=src.index('val legacyMeshBackdrop')
    st=src.index('fullArtworkBlurContent(',a)
    code=blank(src[st:])
    end=st+close_of(code,'(',')',code.index('('))+1
    src=src[:end]+'\n                    PlayerPlatform.host.MikuBackdrop(Modifier.fillMaxSize())\n                    MikuScrim(lyricsOpen = lyricsOpen)'+src[end:]

    # 3) move the "Playing from..." caption off the top centre when on the main player
    sub_once('                        if (!hideSongStatus) {\n', '                        if (!hideSongStatus && (lyricsOpen || queueOpen)) {\n')

    # 4) top-left small cover icon (opens queue) + bottom-right track text when neither queue nor lyrics is open
    anchor=src.index('// ---- Top and centre: artwork, then the credits ----')
    b=src.index('BoxWithConstraints(',anchor)
    src=src[:b]+'''if (!queueOpen && !lyricsOpen) {
                        MikuTrackText(
                            song = song,
                            originText = if (!hideSongStatus) playbackOriginText(song, playedBy) else null,
                            onOriginClick = openPlaybackOrigin,
                            coverUrl = remoteArt,
                            onCoverClick = toggleQueue,
                            modifier = Modifier.weight(1f).fillMaxWidth(),
                        )
                    } else '''+src[b:]

    # 5) compact the lower player deck into the bottom-right blue space on the main player
    sub_once(
        '''                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier.onSizeChanged { size ->''',
        '''                    val mikuCompactCorner = !lyricsOpen && !queueOpen
                    Column(
                        horizontalAlignment = if (mikuCompactCorner) Alignment.End else Alignment.CenterHorizontally,
                        modifier = Modifier.fillMaxWidth().onSizeChanged { size ->''',
    )
    sub_once(
        '''                    Column(
                        modifier = Modifier
                            .widthIn(max = PLAYER_MAX_WIDTH)
                            .fillMaxWidth(),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {''',
        '''                    Column(
                        modifier = if (mikuCompactCorner) {
                            Modifier.fillMaxWidth(0.68f)
                        } else {
                            Modifier
                                .widthIn(max = PLAYER_MAX_WIDTH)
                                .fillMaxWidth()
                        },
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {''',
    )
    sub_once(
        '''                            onNext = onNext,
                            animationsActive = !lyricPicker.picking &&''',
        '''                            onNext = onNext,
                            compact = mikuCompactCorner,
                            animationsActive = !lyricPicker.picking &&''',
    )
    sub_once(
        '                        Spacer(Modifier.height(8.dp + controlSpread / 2))',
        '                        Spacer(Modifier.height(if (mikuCompactCorner) 4.dp else 8.dp + controlSpread / 2))',
    )
    sub_once(
        '                        Spacer(Modifier.height(12.dp + controlSpread / 2))',
        '                        Spacer(Modifier.height(if (mikuCompactCorner) 6.dp else 12.dp + controlSpread / 2))',
    )
    sub_once(
        '''                        Spacer(Modifier.height(6.dp))
                    } else {''',
        '''                        Spacer(Modifier.height(if (mikuCompactCorner) 2.dp else 6.dp))
                    } else {''',
    )
    sub_once(
        '''                        Spacer(Modifier.height(run / 2 - lift))
                        transport()
                        Spacer(Modifier.height(run / 2 + lift))''',
        '''                        Spacer(Modifier.height(if (mikuCompactCorner) 10.dp else run / 2 - lift))
                        transport()
                        Spacer(Modifier.height(if (mikuCompactCorner) 10.dp else run / 2 + lift))''',
    )
    sub_once(
        '''                    playerActions()
                    Spacer(Modifier.height(18.dp))''',
        '''                    playerActions()
                    Spacer(Modifier.height(if (mikuCompactCorner) 8.dp else 18.dp))''',
    )

    np_.write_text(src)
    print('animated player added')
