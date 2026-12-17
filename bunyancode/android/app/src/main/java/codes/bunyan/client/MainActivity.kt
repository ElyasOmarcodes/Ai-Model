package codes.bunyan.client

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.draw.*
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.*
import androidx.compose.ui.text.style.*
import androidx.compose.ui.unit.*
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.navigation.compose.*
import kotlinx.coroutines.launch

private val Green = Color(0xFF009458)
private val Navy = Color(0xFF013543)
private val Mint = Color(0xFF0FE8B3)
private val Teal = Color(0xFF0A5B6B)
private val Paper = Color(0xFFF4F7F6)
private val Ink = Color(0xFF102B32)
private val Slate = Color(0xFF65777B)
private val Line = Color(0xFFE5ECE9)
private val Sora = FontFamily(Font(R.font.sora, FontWeight.Normal), Font(R.font.sora, FontWeight.Medium), Font(R.font.sora, FontWeight.SemiBold), Font(R.font.sora, FontWeight.Bold))
private val Vazir = FontFamily(Font(R.font.vazirmatn, FontWeight.Normal), Font(R.font.vazirmatn, FontWeight.Medium), Font(R.font.vazirmatn, FontWeight.Bold))

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(244,247,246)
        window.navigationBarColor = android.graphics.Color.WHITE
        window.decorView.systemUiVisibility = android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR
        setContent { BunyanApp() }
    }
}

@Composable private fun BunyanApp() {
    var language by remember { mutableStateOf("en") }
    var admin by remember { mutableStateOf(false) }
    val nav = rememberNavController()
    val direction = if (language == "en") LayoutDirection.Ltr else LayoutDirection.Rtl
    CompositionLocalProvider(LocalLayoutDirection provides direction) {
        MaterialTheme(
            colorScheme = lightColorScheme(primary=Green, onPrimary=Color.White, secondary=Teal, background=Paper, surface=Color.White, onSurface=Ink),
            typography = Typography(
                headlineLarge = androidx.compose.ui.text.TextStyle(fontFamily=if(language=="en") Sora else Vazir, fontWeight=FontWeight.Bold),
                titleLarge = androidx.compose.ui.text.TextStyle(fontFamily=if(language=="en") Sora else Vazir, fontWeight=FontWeight.Bold),
                bodyLarge = androidx.compose.ui.text.TextStyle(fontFamily=if(language=="en") Sora else Vazir),
                bodyMedium = androidx.compose.ui.text.TextStyle(fontFamily=if(language=="en") Sora else Vazir)
            )
        ) {
            Scaffold(
                containerColor=Paper,
                bottomBar = {
                    NavigationBar(containerColor=Color.White, tonalElevation=0.dp, windowInsets=WindowInsets.navigationBars) {
                        val current = nav.currentBackStackEntryAsState().value?.destination?.route
                        listOf(
                            Triple("home", Icons.Outlined.Home, tr(language,"Home","کور","خانه")),
                            Triple("projects", Icons.Outlined.WorkOutline, tr(language,"Work","پروژې","پروژه‌ها")),
                            Triple("submit", Icons.Outlined.AddCircleOutline, tr(language,"Start","پیل","شروع")),
                            Triple("support", Icons.Outlined.ChatBubbleOutline, tr(language,"Help","مرسته","پشتیبانی")),
                            Triple("account", Icons.Outlined.PersonOutline, tr(language,"Account","حساب","حساب"))
                        ).forEach { (route, icon, title) ->
                            NavigationBarItem(
                                selected=current==route,
                                onClick={ nav.navigate(route) { launchSingleTop=true; restoreState=true } },
                                icon={ Icon(icon,null, modifier=Modifier.size(21.dp)) },
                                label={ Text(title,fontSize=10.sp,fontWeight=if(current==route) FontWeight.SemiBold else FontWeight.Normal) },
                                colors=NavigationBarItemDefaults.colors(selectedIconColor=Green,selectedTextColor=Green,indicatorColor=Color(0xFFE8F6F0),unselectedIconColor=Slate,unselectedTextColor=Slate)
                            )
                        }
                    }
                }
            ) { padding ->
                NavHost(navController=nav,startDestination="home",modifier=Modifier.padding(padding), enterTransition={ fadeIn(tween(180))+ slideInHorizontally(tween(220)){it/18} }, exitTransition={ fadeOut(tween(120)) }) {
                    composable("home") { HomeScreen(language,{nav.navigate("submit")},{nav.navigate("projects")}) }
                    composable("projects") { ProjectsScreen(language) }
                    composable("submit") { SubmitScreen(language) }
                    composable("support") { SupportScreen(language) }
                    composable("account") { AccountScreen(language,admin,{admin=it},{language=it}) }
                }
            }
        }
    }
}

private fun tr(lang:String,en:String,ps:String,fa:String)=when(lang){"ps"->ps;"fa"->fa;else->en}

@Composable private fun BrandHeader(lang:String, subtitle:String) {
    Row(Modifier.fillMaxWidth().padding(horizontal=20.dp,vertical=14.dp),verticalAlignment=Alignment.CenterVertically) {
        Image(painterResource(R.drawable.bunyan_logo),contentDescription="BunyanCode",modifier=Modifier.width(158.dp).height(46.dp),contentScale=ContentScale.Fit)
        Spacer(Modifier.weight(1f))
        Surface(color=Color.White,shape=CircleShape,border=BorderStroke(1.dp,Line)) {
            Row(Modifier.padding(horizontal=12.dp,vertical=8.dp),verticalAlignment=Alignment.CenterVertically) {
                Box(Modifier.size(7.dp).background(Green,CircleShape))
                Spacer(Modifier.width(7.dp))
                Text(tr(lang,"Digital studio","ډیجیټلي سټوډیو","استودیوی دیجیتال"),fontSize=10.sp,color=Slate,fontWeight=FontWeight.Medium)
            }
        }
    }
}

@Composable private fun PatternBackdrop(modifier:Modifier=Modifier) {
    Canvas(modifier) {
        val cell=48.dp.toPx()
        for (row in 0..8) for (col in 0..14) {
            val x=col*cell+(if(row%2==0) 0f else cell/2)
            val y=row*cell
            val path=Path().apply {
                moveTo(x+cell*.18f,y); lineTo(x+cell*.82f,y); lineTo(x+cell,y+cell*.18f)
                lineTo(x+cell,y+cell*.82f); lineTo(x+cell*.82f,y+cell); lineTo(x+cell*.18f,y+cell)
                lineTo(x,y+cell*.82f); lineTo(x,y+cell*.18f); close()
            }
            drawPath(path,color=Mint.copy(alpha=.055f),style=Stroke(width=1.dp.toPx()))
        }
    }
}

@Composable private fun HomeScreen(lang:String,onStart:()->Unit,onProjects:()->Unit) {
    LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=28.dp)) {
        item { BrandHeader(lang,tr(lang,"Engineering solid software.","کلک بنسټ، هوښیار کوډ","مهندسی نرم‌افزار مستحکم")) }
        item {
            Box(Modifier.padding(horizontal=16.dp).fillMaxWidth().clip(RoundedCornerShape(30.dp)).background(Brush.linearGradient(listOf(Navy,Color(0xFF064B54),Color(0xFF07313D))))) {
                PatternBackdrop(Modifier.matchParentSize())
                Column(Modifier.padding(horizontal=24.dp,vertical=27.dp)) {
                    Row(verticalAlignment=Alignment.CenterVertically) {
                        Surface(color=Mint.copy(alpha=.13f),shape=CircleShape) { Text("BUNYANCODE",color=Mint,fontSize=10.sp,fontWeight=FontWeight.Bold,letterSpacing=1.4.sp,modifier=Modifier.padding(horizontal=12.dp,vertical=8.dp)) }
                        Spacer(Modifier.weight(1f))
                        Icon(Icons.Outlined.Verified,color=Mint,contentDescription=null)
                    }
                    Spacer(Modifier.height(22.dp))
                    Text(tr(lang,"Engineering ideas into reality.","نظریې په حقیقت بدلوو.","ایده‌ها را به واقعیت تبدیل می‌کنیم."),color=Color.White,fontSize=29.sp,lineHeight=38.sp,fontWeight=FontWeight.Bold,letterSpacing=(-.6).sp)
                    Spacer(Modifier.height(12.dp))
                    Text(tr(lang,"Thoughtful design. Solid engineering. Digital products made to move your business forward.","ښکلی ډیزاین، پیاوړې انجینري او داسې ډیجیټلي محصولات چې ستاسو کاروبار مخته وړي.","طراحی سنجیده، مهندسی قدرتمند و محصولات دیجیتالی برای رشد کسب‌وکار شما."),color=Color.White.copy(alpha=.78f),fontSize=13.sp,lineHeight=22.sp)
                    Spacer(Modifier.height(24.dp))
                    Button(onClick=onStart,modifier=Modifier.fillMaxWidth().height(54.dp),shape=RoundedCornerShape(17.dp),colors=ButtonDefaults.buttonColors(containerColor=Mint,contentColor=Navy),elevation=ButtonDefaults.buttonElevation(defaultElevation=0.dp,pressedElevation=2.dp)) {
                        Text(tr(lang,"Start your project","خپله پروژه پیل کړئ","پروژه‌تان را آغاز کنید"),fontWeight=FontWeight.Bold)
                        Spacer(Modifier.width(8.dp)); Icon(Icons.Outlined.ArrowForward,null,Modifier.size(18.dp))
                    }
                    TextButton(onClick=onProjects,modifier=Modifier.align(Alignment.CenterHorizontally)) { Text(tr(lang,"Explore our work","زموږ کارونه وګورئ","دیدن نمونه‌کارها"),color=Color.White.copy(alpha=.9f)) }
                }
            }
        }
        item { SectionHeading(tr(lang,"What we do","زموږ خدمتونه","خدمات ما"),tr(lang,"Digital solutions, built with care","ډیجیټلي حل‌لارې په پاملرنې جوړوو","راهکارهای دیجیتال با دقت ساخته می‌شوند")) }
        item {
            Column(Modifier.padding(horizontal=16.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                ServiceCard(Icons.Outlined.PhoneAndroid,tr(lang,"Mobile applications","موبایل اپلېکېشنونه","اپلیکیشن‌های موبایل"),tr(lang,"Android and iOS experiences","Android او iOS اپونه","تجربه‌های اندروید و iOS"),"01")
                ServiceCard(Icons.Outlined.Language,tr(lang,"Websites & platforms","وېب‌سایټونه او پلېټفارمونه","وب‌سایت‌ها و پلتفرم‌ها"),tr(lang,"Modern websites and business systems","عصري وېب‌سایټونه او سوداګریز سیستمونه","وب‌سایت‌های مدرن و سیستم‌های تجاری"),"02")
                ServiceCard(Icons.Outlined.Hub,tr(lang,"AI & automation","مصنوعي ځیرکتیا او اتومات","هوش مصنوعی و خودکارسازی"),tr(lang,"Smarter tools and workflows","هوښیار وسایل او کاري بهیرونه","ابزارها و گردش‌کارهای هوشمند"),"03")
                ServiceCard(Icons.Outlined.CloudQueue,tr(lang,"Infrastructure & systems","زیربنا او سیسټمونه","زیرساخت و سیستم‌ها"),tr(lang,"Reliable foundations for growth","د ودې لپاره باوري بنسټونه","زیرساخت قابل‌اعتماد برای رشد"),"04")
            }
        }
        item {
            Column(Modifier.padding(20.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Color(0xFFE8F4EF)).padding(20.dp)) {
                Text(tr(lang,"Built on strong foundations.","پر کلکو بنسټونو جوړ.","بر پایه‌های محکم ساخته شده."),fontSize=19.sp,fontWeight=FontWeight.Bold,color=Navy)
                Spacer(Modifier.height(7.dp))
                Text(tr(lang,"Bunyan means a strong structure. We bring that spirit to every line of code.","بنیان د یوه کلک جوړښت معنا لري؛ موږ همدا روح هر کوډ ته راوړو.","بنیان یعنی ساختاری استوار؛ ما همین روح را در هر خط کد جاری می‌کنیم."),fontSize=12.sp,color=Slate,lineHeight=20.sp)
            }
        }
    }
}

@Composable private fun SectionHeading(title:String,subtitle:String) {
    Column(Modifier.padding(start=22.dp,end=22.dp,top=27.dp,bottom=14.dp)) {
        Text(title,fontSize=20.sp,fontWeight=FontWeight.Bold,color=Navy)
        Spacer(Modifier.height(4.dp)); Text(subtitle,fontSize=11.sp,color=Slate)
    }
}
@Composable private fun ServiceCard(icon:androidx.compose.ui.graphics.vector.ImageVector,title:String,desc:String,num:String) {
    Surface(color=Color.White,shape=RoundedCornerShape(20.dp),border=BorderStroke(1.dp,Line),shadowElevation=0.dp) {
        Row(Modifier.fillMaxWidth().padding(16.dp),verticalAlignment=Alignment.CenterVertically) {
            Box(Modifier.size(48.dp).clip(RoundedCornerShape(15.dp)).background(Color(0xFFEAF6F0)),contentAlignment=Alignment.Center) { Icon(icon,null,tint=Green,modifier=Modifier.size(23.dp)) }
            Column(Modifier.weight(1f).padding(horizontal=14.dp)) {
                Text(title,fontSize=14.sp,fontWeight=FontWeight.SemiBold,color=Navy)
                Spacer(Modifier.height(3.dp)); Text(desc,fontSize=11.sp,color=Slate)
            }
            Text(num,fontSize=11.sp,color=Green,fontWeight=FontWeight.Bold)
        }
    }
}

@Composable private fun PageTitle(lang:String,kicker:String,title:String,subtitle:String) {
    Column(Modifier.padding(horizontal=22.dp,vertical=18.dp)) {
        Text(kicker.uppercase(),fontSize=10.sp,color=Green,fontWeight=FontWeight.Bold,letterSpacing=1.4.sp)
        Spacer(Modifier.height(8.dp)); Text(title,fontSize=27.sp,lineHeight=34.sp,fontWeight=FontWeight.Bold,color=Navy)
        Spacer(Modifier.height(7.dp)); Text(subtitle,fontSize=12.sp,lineHeight=20.sp,color=Slate)
    }
}

@Composable private fun ProjectsScreen(lang:String) {
    LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=24.dp)) {
        item { BrandHeader(lang,tr(lang,"Selected work","غوره شوې پروژې","پروژه‌های منتخب")) }
        item { PageTitle(lang,"PORTFOLIO",tr(lang,"Made to make a difference.","د اغېز لپاره جوړ شوي.","برای ایجاد تفاوت ساخته شده‌اند."),tr(lang,"A growing collection of digital products and solutions by BunyanCode.","د بنیان کوډ د ډیجیټلي محصولاتو او حل‌لارو مخ پر زیاتېدونکی ټولګه.","مجموعه‌ای رو به رشد از محصولات و راهکارهای دیجیتال بنیان‌کد.")) }
        item {
            Column(Modifier.padding(horizontal=16.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Color.White).padding(24.dp),horizontalAlignment=Alignment.CenterHorizontally) {
                Box(Modifier.size(76.dp).clip(RoundedCornerShape(24.dp)).background(Color(0xFFEAF6F0)),contentAlignment=Alignment.Center) { Icon(Icons.Outlined.Workspaces,color=Green,modifier=Modifier.size(34.dp),contentDescription=null) }
                Spacer(Modifier.height(16.dp)); Text(tr(lang,"Something good is taking shape.","یو ښه کار د جوړېدو په حال کې دی.","یک کار ارزشمند در حال شکل‌گیری است."),fontWeight=FontWeight.Bold,fontSize=17.sp,color=Navy,textAlign=TextAlign.Center)
                Spacer(Modifier.height(7.dp)); Text(tr(lang,"Our featured projects will appear here soon. In the meantime, tell us what you want to build.","زموږ غوره پروژې به ډېر ژر دلته ښکاره شي. تر هغه وخته خپله نظریه راسره شریکه کړئ.","به‌زودی پروژه‌های منتخب ما اینجا نمایش داده می‌شوند. فعلاً ایده خود را با ما در میان بگذارید."),fontSize=12.sp,color=Slate,lineHeight=20.sp,textAlign=TextAlign.Center)
            }
        }
    }
}

@Composable private fun SubmitScreen(lang:String) {
    var name by remember { mutableStateOf("") }; var type by remember { mutableStateOf("Mobile application") }
    var details by remember { mutableStateOf("") }; var budget by remember { mutableStateOf("") }; var email by remember { mutableStateOf("") }
    var sent by remember { mutableStateOf(false) }
    LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=28.dp)) {
        item { BrandHeader(lang,tr(lang,"Let's build together","راځئ یوځای یې جوړ کړو","بیایید باهم بسازیم")) }
        item { PageTitle(lang,"START A PROJECT",tr(lang,"Tell us your big idea.","خپله لویه نظریه راسره شریکه کړئ.","ایده بزرگ‌تان را با ما در میان بگذارید."),tr(lang,"A few details will help our team understand what you need.","څو لنډ معلومات به زموږ له ټیم سره ستاسو د اړتیا په پېژندلو کې مرسته وکړي.","چند جزئیات به به تیم ما کمک می‌کند نیازتان را بهتر بشناسد.")) }
        item {
            Column(Modifier.padding(horizontal=16.dp).clip(RoundedCornerShape(24.dp)).background(Color.White).padding(18.dp),verticalArrangement=Arrangement.spacedBy(13.dp)) {
                FormField(tr(lang,"Project name","د پروژې نوم","نام پروژه"),name,{name=it},tr(lang,"e.g. My new app","لکه: زما نوی اپ","مثلاً اپلیکیشن جدید من"))
                FormField("Email",email,{email=it},"name@example.com")
                Text(tr(lang,"What are you looking to build?","څه شی جوړول غواړئ؟","چه چیزی می‌خواهید بسازید؟"),fontSize=12.sp,fontWeight=FontWeight.SemiBold,color=Navy)
                listOf("Mobile application","Website / Web system","AI & Automation","Custom software","Other").forEach { option ->
                    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(if(type==option) Color(0xFFEAF6F0) else Paper).clickable { type=option }.padding(horizontal=10.dp,vertical=2.dp),verticalAlignment=Alignment.CenterVertically) {
                        RadioButton(selected=type==option,onClick={type=option},colors=RadioButtonDefaults.colors(selectedColor=Green))
                        Text(option,fontSize=12.sp,color=Ink)
                    }
                }
                OutlinedTextField(details,{details=it},modifier=Modifier.fillMaxWidth(),label={Text(tr(lang,"Project details","د پروژې جزییات","جزئیات پروژه"))},placeholder={Text(tr(lang,"What should it do?","څه کار باید وکړي؟","چه کاری باید انجام دهد؟"))},minLines=4,shape=RoundedCornerShape(15.dp))
                FormField(tr(lang,"Estimated budget (optional)","اټکلي بودیجه (اختیاري)","بودجه تقریبی (اختیاری)"),budget,{budget=it},tr(lang,"Your preferred range","ستاسو خوښه شوې اندازه","محدوده موردنظر شما"))
                Button(onClick={sent=true},enabled=name.isNotBlank() && email.contains("@") && details.isNotBlank(),modifier=Modifier.fillMaxWidth().height(52.dp),shape=RoundedCornerShape(15.dp)) {
                    Text(tr(lang,"Review project request","د پروژې غوښتنه بیا وګورئ","بررسی درخواست پروژه"),fontWeight=FontWeight.Bold)
                    Spacer(Modifier.width(8.dp)); Icon(Icons.Outlined.ArrowForward,null,Modifier.size(18.dp))
                }
                if(sent) Text(tr(lang,"Preview only: secure project submission will be enabled when the backend is connected.","دا اوس یوازې مخکتنه ده؛ د خوندي ثبت سیستم به د Backend له نښلولو وروسته فعال شي.","این فقط پیش‌نمایش است؛ ثبت امن پس از اتصال بک‌اند فعال می‌شود."),fontSize=11.sp,color=Teal)
            }
        }
    }
}
@Composable private fun FormField(label:String,value:String,onValue:(String)->Unit,placeholder:String) {
    OutlinedTextField(value,onValue,modifier=Modifier.fillMaxWidth(),label={Text(label,fontSize=12.sp)},placeholder={Text(placeholder,fontSize=12.sp)},singleLine=true,shape=RoundedCornerShape(15.dp),colors=OutlinedTextFieldDefaults.colors(focusedBorderColor=Green,unfocusedBorderColor=Line))
}

@Composable private fun SupportScreen(lang:String) {
    LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=24.dp)) {
        item { BrandHeader(lang,tr(lang,"Here when you need us","کله چې اړتیا لرئ، موږ شته یو","هر زمان نیاز داشتید، کنار شما هستیم")) }
        item { PageTitle(lang,"SUPPORT",tr(lang,"Let's talk.","راځئ خبرې وکړو.","بیایید گفتگو کنیم."),tr(lang,"Our team is ready to help you move forward.","زموږ ټیم چمتو دی چې ستاسو د پرمختګ مرسته وکړي.","تیم ما آماده است تا به پیشرفت شما کمک کند.")) }
        item {
            Column(Modifier.padding(horizontal=16.dp),verticalArrangement=Arrangement.spacedBy(11.dp)) {
                SupportTile(Icons.Outlined.Email,"Email","hello@bunyan.codes",tr(lang,"For project and business enquiries","د پروژو او سوداګریزو اړیکو لپاره","برای درخواست‌های پروژه و همکاری"))
                SupportTile(Icons.Outlined.Language,"Website","bunyan.codes",tr(lang,"Discover BunyanCode online","بنیان کوډ په انټرنېټ کې وګورئ","بنیان‌کد را در وب ببینید"))
                Surface(color=Color(0xFFEAF6F0),shape=RoundedCornerShape(20.dp)) {
                    Row(Modifier.padding(18.dp),verticalAlignment=Alignment.CenterVertically) {
                        Icon(Icons.Outlined.Forum,null,tint=Green,modifier=Modifier.size(27.dp))
                        Column(Modifier.weight(1f).padding(horizontal=13.dp)) {
                            Text(tr(lang,"Client messaging","د مشتریانو پیغامونه","پیام‌رسانی مشتریان"),fontWeight=FontWeight.SemiBold,color=Navy,fontSize=14.sp)
                            Text(tr(lang,"A private support inbox is planned for a future update.","شخصي د ملاتړ صندوق په راتلونکې اپډېټ کې راځي.","صندوق پشتیبانی خصوصی در به‌روزرسانی آینده ارائه می‌شود."),fontSize=11.sp,color=Slate)
                        }
                        Surface(color=Color.White,shape=CircleShape) { Text("Soon",fontSize=9.sp,color=Green,modifier=Modifier.padding(horizontal=9.dp,vertical=6.dp)) }
                    }
                }
            }
        }
    }
}
@Composable private fun SupportTile(icon:androidx.compose.ui.graphics.vector.ImageVector,title:String,value:String,desc:String) {
    Surface(color=Color.White,shape=RoundedCornerShape(19.dp),border=BorderStroke(1.dp,Line)) {
        Row(Modifier.fillMaxWidth().padding(17.dp),verticalAlignment=Alignment.CenterVertically) {
            Box(Modifier.size(46.dp).clip(RoundedCornerShape(14.dp)).background(Color(0xFFEAF6F0)),contentAlignment=Alignment.Center) { Icon(icon,null,tint=Green) }
            Column(Modifier.weight(1f).padding(horizontal=13.dp)) { Text(title,fontSize=14.sp,fontWeight=FontWeight.SemiBold,color=Navy); Text(value,fontSize=12.sp,color=Green); Text(desc,fontSize=10.sp,color=Slate) }
            Icon(Icons.Outlined.ArrowOutward,null,tint=Slate,modifier=Modifier.size(17.dp))
        }
    }
}

@Composable private fun AccountScreen(lang:String,admin:Boolean,onAdmin:(Boolean)->Unit,onLang:(String)->Unit) {
    LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=28.dp)) {
        item { BrandHeader(lang,tr(lang,"Your BunyanCode space","ستاسې د بنیان کوډ حساب","فضای شما در بنیان‌کد")) }
        item {
            Column(Modifier.padding(horizontal=16.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Brush.linearGradient(listOf(Navy,Teal))).padding(21.dp)) {
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Box(Modifier.size(52.dp).clip(CircleShape).background(Mint.copy(alpha=.15f)),contentAlignment=Alignment.Center) { Icon(Icons.Outlined.PersonOutline,null,tint=Mint,modifier=Modifier.size(28.dp)) }
                    Column(Modifier.weight(1f).padding(horizontal=13.dp)) {
                        Text(tr(lang,"Welcome to BunyanCode","بنیان کوډ ته ښه راغلاست","به بنیان‌کد خوش آمدید"),fontSize=17.sp,fontWeight=FontWeight.Bold,color=Color.White)
                        Text(tr(lang,"Your ideas deserve solid engineering.","ستاسو نظریې د پیاوړې انجینرۍ وړ دي.","ایده‌های شما شایسته مهندسی قدرتمند هستند."),fontSize=10.sp,color=Color.White.copy(alpha=.72f))
                    }
                    Image(painterResource(R.drawable.bunyan_app_icon),null,Modifier.size(42.dp).clip(RoundedCornerShape(12.dp)))
                }
                Spacer(Modifier.height(20.dp))
                Button(onClick={},modifier=Modifier.fillMaxWidth().height(49.dp),shape=RoundedCornerShape(14.dp),colors=ButtonDefaults.buttonColors(containerColor=Mint,contentColor=Navy)) { Icon(Icons.Outlined.GMobiledata,null); Spacer(Modifier.width(8.dp)); Text(tr(lang,"Continue with Google","له Google سره دوام","ادامه با گوگل"),fontWeight=FontWeight.Bold) }
                OutlinedButton(onClick={},modifier=Modifier.fillMaxWidth().height(49.dp),shape=RoundedCornerShape(14.dp),border=BorderStroke(1.dp,Color.White.copy(alpha=.45f)),colors=ButtonDefaults.outlinedButtonColors(contentColor=Color.White)) { Icon(Icons.Outlined.Email,null); Spacer(Modifier.width(8.dp)); Text(tr(lang,"Continue with email","د ایمیل له لارې دوام","ادامه با ایمیل")) }
            }
        }
        item {
            Column(Modifier.padding(20.dp)) {
                Text(tr(lang,"Preferences","تنظیمات","تنظیمات"),fontSize=18.sp,fontWeight=FontWeight.Bold,color=Navy)
                Spacer(Modifier.height(12.dp))
                Surface(color=Color.White,shape=RoundedCornerShape(18.dp),border=BorderStroke(1.dp,Line)) {
                    Column(Modifier.padding(16.dp)) {
                        Row(verticalAlignment=Alignment.CenterVertically) { Icon(Icons.Outlined.Language,null,tint=Green); Text(tr(lang,"App language","د اپ ژبه","زبان برنامه"),modifier=Modifier.padding(horizontal=10.dp),fontWeight=FontWeight.SemiBold,color=Navy) }
                        Spacer(Modifier.height(12.dp))
                        Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                            listOf("en" to "English","ps" to "پښتو","fa" to "دری").forEach { (code,title) ->
                                FilterChip(selected=lang==code,onClick={onLang(code)},label={Text(title,fontSize=11.sp)},colors=FilterChipDefaults.filterChipColors(selectedContainerColor=Color(0xFFE5F4ED),selectedLabelColor=Green))
                            }
                        }
                    }
                }
                Spacer(Modifier.height(18.dp))
                Text(tr(lang,"Developer tools","د پراختیاکوونکي وسایل","ابزار توسعه‌دهنده"),fontSize=18.sp,fontWeight=FontWeight.Bold,color=Navy)
                Spacer(Modifier.height(10.dp))
                Surface(color=Color.White,shape=RoundedCornerShape(18.dp),border=BorderStroke(1.dp,Line)) {
                    Column(Modifier.padding(16.dp)) {
                        Row(verticalAlignment=Alignment.CenterVertically) {
                            Column(Modifier.weight(1f)) { Text("Admin preview",fontWeight=FontWeight.SemiBold,color=Navy,fontSize=13.sp); Text("Local prototype only",fontSize=10.sp,color=Slate) }
                            Switch(checked=admin,onCheckedChange=onAdmin,colors=SwitchDefaults.colors(checkedThumbColor=Color.White,checkedTrackColor=Green))
                        }
                        AnimatedVisibility(admin) {
                            Column(verticalArrangement=Arrangement.spacedBy(8.dp)) {
                                HorizontalDivider(color=Line)
                                listOf("Project requests","Client accounts","Support inbox","Published projects").forEach { item ->
                                    Row(Modifier.fillMaxWidth().padding(vertical=6.dp),verticalAlignment=Alignment.CenterVertically) {
                                        Icon(Icons.Outlined.Dashboard,null,tint=Green,modifier=Modifier.size(18.dp))
                                        Text(item,modifier=Modifier.padding(horizontal=10.dp),fontSize=12.sp,color=Ink)
                                        Spacer(Modifier.weight(1f)); Icon(Icons.Outlined.ChevronRight,null,tint=Slate,modifier=Modifier.size(17.dp))
                                    }
                                }
                                Text("Production admin access must be protected by backend roles. This switch is not authentication.",fontSize=10.sp,color=Slate,lineHeight=16.sp)
                            }
                        }
                    }
                }
                Spacer(Modifier.height(20.dp))
                Text("BunyanCode  •  Engineering solid software.",fontSize=10.sp,color=Slate)
                Text("Version 1.1 • UI preview",fontSize=9.sp,color=Slate)
            }
        }
    }
}
