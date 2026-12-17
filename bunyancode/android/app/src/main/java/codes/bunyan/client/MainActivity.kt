package codes.bunyan.client

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.animation.*
import androidx.compose.animation.core.tween
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.*
import androidx.navigation.compose.*

private val Green = Color(0xFF009458)
private val Navy = Color(0xFF013543)
private val Mint = Color(0xFF0FE8B3)
private val Teal = Color(0xFF0A5B6B)
private val Paper = Color(0xFFF4F7F6)
private val Ink = Color(0xFF0B1F26)
private val Slate = Color(0xFF5B6B70)
private val Mist = Color(0xFFD7E1DE)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { BunyanApp() }
    }
}

@Composable
private fun BunyanApp() {
    var language by remember { mutableStateOf("en") }
    var admin by remember { mutableStateOf(false) }
    val nav = rememberNavController()
    MaterialTheme(colorScheme = lightColorScheme(primary = Green, secondary = Teal, background = Paper, surface = Color.White)) {
        Scaffold(
            containerColor = Paper,
            bottomBar = {
                NavigationBar(containerColor = Color.White) {
                    val items = listOf("home" to Icons.Default.Home, "projects" to Icons.Default.Workspaces, "submit" to Icons.Default.AddCircle, "support" to Icons.Default.Chat, "account" to Icons.Default.Person)
                    items.forEach { (route, icon) ->
                        NavigationBarItem(
                            selected = nav.currentBackStackEntryAsState().value?.destination?.route == route,
                            onClick = { nav.navigate(route) { launchSingleTop = true; restoreState = true } },
                            icon = { Icon(icon, null) },
                            label = { Text(label(route, language), fontSize = 10.sp) }
                        )
                    }
                }
            }
        ) { padding ->
            NavHost(navController = nav, startDestination = "home", modifier = Modifier.padding(padding)) {
                composable("home") { HomeScreen(language, onStart = { nav.navigate("submit") }, onProjects = { nav.navigate("projects") }) }
                composable("projects") { ProjectsScreen(language) }
                composable("submit") { SubmitScreen(language) }
                composable("support") { SupportScreen(language) }
                composable("account") { AccountScreen(language, admin, { admin = it }, { language = it }) }
            }
        }
    }
}

private fun label(key: String, lang: String) = when(lang) {
    "ps" -> mapOf("home" to "کور", "projects" to "پروژې", "submit" to "سپارل", "support" to "ملاتړ", "account" to "حساب")[key] ?: key
    "fa" -> mapOf("home" to "خانه", "projects" to "پروژه‌ها", "submit" to "ثبت پروژه", "support" to "پشتیبانی", "account" to "حساب")[key] ?: key
    else -> mapOf("home" to "Home", "projects" to "Projects", "submit" to "Start", "support" to "Support", "account" to "Account")[key] ?: key
}
private fun tr(lang:String, en:String, ps:String, fa:String) = when(lang) { "ps" -> ps; "fa" -> fa; else -> en }

@Composable private fun Header(lang:String, title:String) {
    Row(Modifier.fillMaxWidth().padding(horizontal=20.dp, vertical=14.dp), verticalAlignment=Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text("BunyanCode", color=Navy, fontSize=21.sp, fontWeight=FontWeight.ExtraBold)
            Text(title, color=Slate, fontSize=12.sp)
        }
        Surface(color=Navy, shape=RoundedCornerShape(14.dp)) { Text("BC", color=Mint, fontWeight=FontWeight.Bold, modifier=Modifier.padding(12.dp)) }
    }
}
@Composable private fun HomeScreen(lang:String,onStart:()->Unit,onProjects:()->Unit) {
    LazyColumn(Modifier.fillMaxSize(), contentPadding=PaddingValues(bottom=24.dp)) {
        item { Header(lang, tr(lang,"Engineering solid software.","کلک بنسټ، هوښیار کوډ","مهندسی نرم‌افزار مستحکم")) }
        item {
            Column(Modifier.fillMaxWidth().padding(16.dp).background(Navy, RoundedCornerShape(28.dp)).padding(24.dp)) {
                Text("BUNYANCODE TECHNOLOGIES", color=Mint, fontSize=11.sp, fontWeight=FontWeight.Bold, letterSpacing=1.5.sp)
                Spacer(Modifier.height(18.dp))
                Text(tr(lang,"Build something solid.","یو پیاوړی شی جوړ کړئ.","چیزی ماندگار بسازید."), color=Color.White, fontSize=30.sp, fontWeight=FontWeight.ExtraBold, lineHeight=36.sp)
                Spacer(Modifier.height(10.dp))
                Text(tr(lang,"Your idea. Our engineering. Let's make it real.","ستاسې نظریه، زموږ انجینري؛ راځئ حقیقت یې کړو.","ایده شما، مهندسی ما؛ بیایید آن را واقعی کنیم."), color=Mist, fontSize=14.sp, lineHeight=22.sp)
                Spacer(Modifier.height(22.dp))
                Button(onClick=onStart, colors=ButtonDefaults.buttonColors(containerColor=Green), shape=RoundedCornerShape(14.dp), modifier=Modifier.fillMaxWidth()) { Text(tr(lang,"Start a project","نوې پروژه وسپارئ","ثبت پروژه جدید"), color=Color.White) }
                TextButton(onClick=onProjects) { Text(tr(lang,"Explore our work →","زموږ پروژې وګورئ ←","مشاهده پروژه‌ها ←"), color=Mint) }
            }
        }
        item { SectionTitle(tr(lang,"What we build","زموږ خدمات","خدمات ما")) }
        item {
            Column(Modifier.padding(horizontal=16.dp), verticalArrangement=Arrangement.spacedBy(10.dp)) {
                ServiceCard(Icons.Default.PhoneAndroid, "Mobile applications", "Android & iOS products")
                ServiceCard(Icons.Default.Language, "Web platforms", "Websites and business systems")
                ServiceCard(Icons.Default.Hub, "Networks & infrastructure", "Reliable digital foundations")
                ServiceCard(Icons.Default.AutoAwesome, "AI & automation", "Intelligent workflows")
            }
        }
        item { SectionTitle(tr(lang,"Built on strong foundations","پر کلکو بنسټونو جوړ","ساخته‌شده بر پایه‌های محکم")) }
        item { Text("BunyanCode  •  Engineering solid software.", color=Slate, modifier=Modifier.padding(horizontal=20.dp, vertical=8.dp), fontSize=12.sp) }
    }
}
@Composable private fun SectionTitle(text:String) { Text(text, color=Navy, fontSize=20.sp, fontWeight=FontWeight.Bold, modifier=Modifier.padding(start=20.dp, top=22.dp, bottom=12.dp)) }
@Composable private fun ServiceCard(icon:androidx.compose.ui.graphics.vector.ImageVector,title:String,desc:String) {
    Surface(color=Color.White, shape=RoundedCornerShape(18.dp), shadowElevation=1.dp) {
        Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment=Alignment.CenterVertically) {
            Surface(color=Color(0xFFE6F5EF), shape=RoundedCornerShape(13.dp)) { Icon(icon,null,tint=Green,modifier=Modifier.padding(12.dp)) }
            Column(Modifier.padding(start=14.dp)) { Text(title,color=Navy,fontWeight=FontWeight.SemiBold); Text(desc,color=Slate,fontSize=12.sp) }
        }
    }
}
@Composable private fun ProjectsScreen(lang:String) {
    Column(Modifier.fillMaxSize()) {
        Header(lang,tr(lang,"Selected work","غوره شوې پروژې","پروژه‌های منتخب"))
        Column(Modifier.padding(20.dp)) {
            Text(tr(lang,"Our projects","زموږ پروژې","پروژه‌های ما"),fontSize=26.sp,fontWeight=FontWeight.Bold,color=Navy)
            Text(tr(lang,"A showcase of products and solutions by BunyanCode.","د بنیان کوډ د محصولاتو او حل‌لارو نندارتون.","نمایش محصولات و راهکارهای بنیان‌کد."),color=Slate)
            Spacer(Modifier.height(18.dp))
            EmptyCard(Icons.Default.Workspaces,tr(lang,"Projects are being curated","پروژې د خپرېدو لپاره چمتو کېږي","پروژه‌ها در حال آماده‌سازی‌اند"),tr(lang,"New releases will appear here.","نوې پروژې به دلته خپرې شي.","پروژه‌های تازه اینجا منتشر می‌شوند."))
        }
    }
}
@Composable private fun SubmitScreen(lang:String) {
    var name by remember { mutableStateOf("") }; var type by remember { mutableStateOf("Mobile application") }
    var details by remember { mutableStateOf("") }; var budget by remember { mutableStateOf("") }; var email by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize()) {
        Header(lang,tr(lang,"New project","نوې پروژه","پروژه جدید"))
        LazyColumn(contentPadding=PaddingValues(20.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
            item { Text(tr(lang,"Tell us what you have in mind.","خپله نظریه راسره شریکه کړئ.","ایده خود را با ما در میان بگذارید."),fontSize=25.sp,fontWeight=FontWeight.Bold,color=Navy) }
            item { OutlinedTextField(name,{name=it},label={Text(tr(lang,"Project title","د پروژې نوم","نام پروژه"))},modifier=Modifier.fillMaxWidth(),singleLine=true) }
            item { OutlinedTextField(email,{email=it},label={Text("Email")},modifier=Modifier.fillMaxWidth(),singleLine=true) }
            item { Text(tr(lang,"Project type","د پروژې ډول","نوع پروژه"),color=Slate) }
            item { Column { listOf("Mobile application","Website / Web system","AI & Automation","Software / Custom system","Other").forEach { item -> Row(verticalAlignment=Alignment.CenterVertically) { RadioButton(type==item,{type=item}); Text(item,color=Ink,fontSize=14.sp) } } } }
            item { OutlinedTextField(details,{details=it},label={Text(tr(lang,"Describe your project","د پروژې تشریح","شرح پروژه"))},modifier=Modifier.fillMaxWidth(),minLines=4) }
            item { OutlinedTextField(budget,{budget=it},label={Text(tr(lang,"Estimated budget (optional)","اټکلي بودیجه (اختیاري)","بودجه تقریبی (اختیاری)"))},modifier=Modifier.fillMaxWidth()) }
            item { Button(onClick={},modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(14.dp)) { Text(tr(lang,"Submit project request","د پروژې غوښتنه وسپارئ","ارسال درخواست پروژه")) } }
            item { Text(tr(lang,"Demo form: secure submission will be connected to your BunyanCode account in the backend phase.","دا د فورم لومړنۍ بڼه ده؛ د ثبت خوندي سیستم به په Backend مرحله کې وصل شي.","این فرم نمایشی است؛ ثبت امن در مرحله بک‌اند وصل می‌شود."),color=Slate,fontSize=11.sp) }
        }
    }
}
@Composable private fun SupportScreen(lang:String) {
    Column(Modifier.fillMaxSize()) {
        Header(lang,tr(lang,"We're here to help","موږ ستاسو د مرستې لپاره یو","برای کمک در کنار شما هستیم"))
        Column(Modifier.padding(20.dp),verticalArrangement=Arrangement.spacedBy(14.dp)) {
            Text(tr(lang,"Talk to our team","زموږ له ټیم سره خبرې وکړئ","با تیم ما گفتگو کنید"),fontSize=25.sp,fontWeight=FontWeight.Bold,color=Navy)
            Text(tr(lang,"Choose a support channel. Your conversations will be kept with your account once sign-in is connected.","د اړیکې لاره وټاکئ. د ننوتلو سیستم له نښلولو وروسته به خبرې ستاسو په حساب کې خوندي وي.","راه ارتباطی را انتخاب کنید. گفتگوها پس از اتصال ورود در حساب شما ذخیره می‌شوند."),color=Slate)
            EmptyCard(Icons.Default.Chat,tr(lang,"In-app messaging","د اپ دننه پیغامونه","پیام‌رسانی درون‌برنامه‌ای"),tr(lang,"Client support inbox — coming in the backend phase.","د مشتریانو د ملاتړ صندوق — په Backend مرحله کې.","صندوق پشتیبانی مشتری — در مرحله بک‌اند."))
            EmptyCard(Icons.Default.Email,"Email","hello@bunyan.codes")
            EmptyCard(Icons.Default.Language,"Website","bunyan.codes")
        }
    }
}
@Composable private fun EmptyCard(icon:androidx.compose.ui.graphics.vector.ImageVector,title:String,desc:String) {
    Surface(color=Color.White,shape=RoundedCornerShape(18.dp),shadowElevation=1.dp) {
        Row(Modifier.fillMaxWidth().padding(16.dp),verticalAlignment=Alignment.CenterVertically) {
            Icon(icon,null,tint=Green,modifier=Modifier.size(28.dp))
            Column(Modifier.padding(start=14.dp)) { Text(title,color=Navy,fontWeight=FontWeight.SemiBold); Text(desc,color=Slate,fontSize=12.sp) }
        }
    }
}
@Composable private fun AccountScreen(lang:String,admin:Boolean,onAdmin:(Boolean)->Unit,onLang:(String)->Unit) {
    Column(Modifier.fillMaxSize()) {
        Header(lang,tr(lang,"Your BunyanCode space","ستاسې د بنیان کوډ حساب","حساب بنیان‌کد"))
        Column(Modifier.padding(20.dp),verticalArrangement=Arrangement.spacedBy(14.dp)) {
            Text(tr(lang,"Welcome","ښه راغلاست","خوش آمدید"),fontSize=26.sp,fontWeight=FontWeight.Bold,color=Navy)
            Text(tr(lang,"Sign in or create an account to manage your projects.","د خپلو پروژو د مدیریت لپاره حساب جوړ یا ننوتل وکړئ.","برای مدیریت پروژه‌ها وارد شوید یا حساب بسازید."),color=Slate)
            Button(onClick={},modifier=Modifier.fillMaxWidth()) { Text(tr(lang,"Continue with Google","له Google سره دوام","ادامه با گوگل")) }
            OutlinedButton(onClick={},modifier=Modifier.fillMaxWidth()) { Text(tr(lang,"Continue with email","د ایمیل له لارې دوام","ادامه با ایمیل")) }
            Text(tr(lang,"Language","ژبه","زبان"),fontWeight=FontWeight.Bold,color=Navy)
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                listOf("en" to "English","ps" to "پښتو","fa" to "دری").forEach { (code,title) ->
                    FilterChip(selected=lang==code,onClick={onLang(code)},label={Text(title)})
                }
            }
            HorizontalDivider()
            Row(verticalAlignment=Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) { Text("Admin mode",fontWeight=FontWeight.Bold,color=Navy); Text("Internal preview only",fontSize=12.sp,color=Slate) }
                Switch(checked=admin,onCheckedChange=onAdmin)
            }
            if(admin) {
                Text("ADMIN CONSOLE",color=Green,fontWeight=FontWeight.Bold)
                listOf("Project requests","Client accounts","Support inbox","Published projects","App announcements").forEach { EmptyCard(Icons.Default.AdminPanelSettings,it,"Admin workspace preview") }
                Text("Admin access is a local prototype toggle. Secure role-based authorization must be enforced by the backend before production.",color=Slate,fontSize=11.sp)
            }
        }
    }
}
