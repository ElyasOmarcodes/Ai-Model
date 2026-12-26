package codes.bunyan.client

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.*
import androidx.compose.ui.draw.*
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.*
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.*
import androidx.compose.ui.text.input.*
import androidx.compose.ui.text.style.*
import androidx.compose.ui.unit.*
import kotlinx.coroutines.delay

private val Green=Color(0xFF009458); private val Navy=Color(0xFF013543); private val Mint=Color(0xFF0FE8B3)
private val Teal=Color(0xFF0A5B6B); private val Paper=Color(0xFFF4F7F6); private val Ink=Color(0xFF0B1F26)
private val Slate=Color(0xFF5B6B70); private val Line=Color(0xFFD7E1DE)
private val Sora=FontFamily(Font(R.font.sora,FontWeight.Normal),Font(R.font.sora,FontWeight.Medium),Font(R.font.sora,FontWeight.SemiBold),Font(R.font.sora,FontWeight.Bold))
private val Manrope=FontFamily(Font(R.font.manrope,FontWeight.Normal),Font(R.font.manrope,FontWeight.Medium),Font(R.font.manrope,FontWeight.SemiBold),Font(R.font.manrope,FontWeight.Bold))
private val Vazir=FontFamily(Font(R.font.vazirmatn,FontWeight.Normal),Font(R.font.vazirmatn,FontWeight.Medium),Font(R.font.vazirmatn,FontWeight.Bold))
private fun tr(l:String,en:String,ps:String,fa:String)=when(l){"ps"->ps;"fa"->fa;else->en}

class MainActivity:ComponentActivity(){
 override fun onCreate(savedInstanceState:Bundle?){super.onCreate(savedInstanceState)
  window.statusBarColor=android.graphics.Color.rgb(244,247,246);window.navigationBarColor=android.graphics.Color.WHITE
  window.decorView.systemUiVisibility=android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR
  setContent{BunyanRoot()}
 }
}

@Composable private fun BunyanRoot(){
 val ctx=LocalContext.current;val prefs=remember{ctx.getSharedPreferences("bunyan",0)}
 var lang by rememberSaveable{mutableStateOf(prefs.getString("lang","ps")?:"ps")}
 var intro by rememberSaveable{mutableStateOf(prefs.getBoolean("intro",false))}
 var logged by rememberSaveable{mutableStateOf(false)}
 var guest by rememberSaveable{mutableStateOf(false)}
 var splash by remember{mutableStateOf(true)}
 var auth by rememberSaveable{mutableStateOf("login")}
 var tab by rememberSaveable{mutableStateOf("home")}
 var message by remember{mutableStateOf("")}
 val snack= remember{SnackbarHostState()}
 LaunchedEffect(Unit){delay(1200);splash=false}
 LaunchedEffect(message){if(message.isNotBlank()){snack.showSnackbar(message);message=""}}
 CompositionLocalProvider(LocalLayoutDirection provides if(lang=="en")LayoutDirection.Ltr else LayoutDirection.Rtl){
  MaterialTheme(colorScheme=lightColorScheme(primary=Green,onPrimary=Color.White,secondary=Teal,background=Paper,surface=Color.White,onSurface=Ink),typography=Typography(
   headlineLarge=androidx.compose.ui.text.TextStyle(fontFamily=if(lang=="en")Sora else Vazir,fontWeight=FontWeight.Bold),
   titleLarge=androidx.compose.ui.text.TextStyle(fontFamily=if(lang=="en")Manrope else Vazir,fontWeight=FontWeight.Bold),
   bodyLarge=androidx.compose.ui.text.TextStyle(fontFamily=if(lang=="en")Manrope else Vazir),bodyMedium=androidx.compose.ui.text.TextStyle(fontFamily=if(lang=="en")Manrope else Vazir))){
   Box(Modifier.fillMaxSize().background(Paper)){
    LightWall(Modifier.fillMaxSize())
    AnimatedContent(if(splash)"splash" else if(!intro)"intro" else if(!logged && !guest)"auth" else "main",
     transitionSpec={fadeIn(tween(350))+scaleIn(animationSpec=tween(350),initialScale=.985f) togetherWith fadeOut(tween(160))},label="app-stage"){stage->
     when(stage){
      "splash"->Splash()
      "intro"->Onboarding(lang,{lang=it;prefs.edit().putString("lang",it).apply()},{intro=true;prefs.edit().putBoolean("intro",true).apply()})
      "auth"->Auth(lang,auth,{auth=it},{message=it},{logged=true;guest=false},{guest=true})
      else->Shell(lang,{lang=it;prefs.edit().putString("lang",it).apply()},tab,{tab=it},{logged=false;guest=false;auth="login"},{message=it})
     }
    }
    SnackbarHost(snack,Modifier.align(Alignment.BottomCenter))
   }
  }
 }
}

@Composable private fun Wall(modifier:Modifier,color:Color){
 Canvas(modifier){
  val sx=size.width/1920f;val sy=size.height/1080f;val tileW=128f*sx;val tileH=56f*sy
  val palette=listOf(Color(0xFF009458),Color(0xFF008F55),Color(0xFF00995B),Color(0xFF03A866),Color(0xFF10B877))
  for(r in 0..((size.height/tileH).toInt()+1))for(c in -1..((size.width/tileW).toInt()+1)){
   val x=c*tileW+(if(r%2==0)0f else -tileW/2);val y=r*tileH
   val w=120f*sx;val h=48f*sy;val cut=12f*sx;val cutY=12f*sy
   val p=Path().apply{moveTo(x+cut,y);lineTo(x+w-cut,y);lineTo(x+w,y+cutY);lineTo(x+w,y+h-cutY);lineTo(x+w-cut,y+h);lineTo(x+cut,y+h);lineTo(x,y+h-cutY);lineTo(x,y+cutY);close()}
   drawPath(p,palette[(r*7+c*3+31).mod(palette.size)].copy(alpha=(color.alpha*.32f).coerceIn(.025f,.32f)))
  }
 }
}
@Composable private fun LightWall(modifier:Modifier){
 Canvas(modifier){
  val sx=size.width/1920f;val sy=size.height/1080f;val tileW=128f*sx;val tileH=56f*sy
  val palette=listOf(Color(0xFFF4F7F6),Color(0xFFEEF3F1),Color(0xFFE6EEEB),Color(0xFFD6EFE5),Color(0xFFBDEBD9))
  for(r in 0..((size.height/tileH).toInt()+1))for(c in -1..((size.width/tileW).toInt()+1)){
   val x=c*tileW+(if(r%2==0)0f else -tileW/2);val y=r*tileH
   val w=120f*sx;val h=48f*sy;val cut=12f*sx;val cutY=12f*sy
   val p=Path().apply{moveTo(x+cut,y);lineTo(x+w-cut,y);lineTo(x+w,y+cutY);lineTo(x+w,y+h-cutY);lineTo(x+w-cut,y+h);lineTo(x+cut,y+h);lineTo(x,y+h-cutY);lineTo(x,y+cutY);close()}
   drawPath(p,palette[(r*5+c*2+17).mod(palette.size)].copy(alpha=.72f))
  }
 }
}
@Composable private fun Splash(){
 val pulse= rememberInfiniteTransition(label="pulse").animateFloat(.94f,1.04f,infiniteRepeatable(tween(1000),RepeatMode.Reverse),label="scale")
 Box(Modifier.fillMaxSize().background(Navy),contentAlignment=Alignment.Center){
  Wall(Modifier.fillMaxSize(),Color.White.copy(alpha=.08f))
  Column(horizontalAlignment=Alignment.CenterHorizontally){
   Image(painterResource(R.drawable.bunyan_app_icon),null,Modifier.size((112*pulse.value).dp).clip(RoundedCornerShape(30.dp)))
   Spacer(Modifier.height(24.dp));Image(painterResource(R.drawable.bunyan_logo),null,Modifier.width(220.dp).height(62.dp),colorFilter=ColorFilter.tint(Color.White))
   Spacer(Modifier.height(13.dp));Text("ENGINEERING SOLID SOFTWARE",fontFamily=Manrope,fontSize=9.sp,letterSpacing=2.sp,color=Mint)
   Spacer(Modifier.height(42.dp));LinearProgressIndicator(Modifier.width(68.dp).height(2.dp).clip(CircleShape),color=Mint,trackColor=Color.White.copy(alpha=.15f))
  }
  Text("BUNYANCODE TECHNOLOGIES",Modifier.align(Alignment.BottomCenter).padding(bottom=30.dp),fontSize=9.sp,letterSpacing=1.5.sp,color=Color.White.copy(alpha=.5f))
 }
}

@Composable private fun Onboarding(lang:String,onLang:(String)->Unit,done:()->Unit){
 var page by rememberSaveable{mutableIntStateOf(0)}
 val titles=listOf(tr(lang,"Built on solid foundations.","پر کلکو بنسټونو جوړ.","بر پایه‌های محکم ساخته شده."),tr(lang,"Software with purpose.","موخه‌لرونکی سافټویر.","نرم‌افزار هدفمند."),tr(lang,"Your idea starts here.","ستاسو نظریه له همدې ځایه پیلېږي.","ایده شما از اینجا آغاز می‌شود."))
 val bodies=listOf(tr(lang,"Thoughtful design and reliable engineering, joined together.","ښکلی ډیزاین او باوري انجینري، په یوه ځای کې.","طراحی سنجیده و مهندسی قابل‌اعتماد در کنار هم."),tr(lang,"Mobile, web, AI and cloud solutions shaped around your needs.","موبایل، وېب، AI او کلاوډ حل‌لارې ستاسو د اړتیاوو لپاره.","راهکارهای موبایل، وب، هوش مصنوعی و ابر، متناسب با نیاز شما."),tr(lang,"Tell us what you want to build. We will help shape the next step.","ووایاست څه جوړول غواړئ؛ موږ به د بل ګام په ټاکلو کې مرسته وکړو.","بگویید چه می‌خواهید بسازید؛ برای گام بعدی همراه‌تان هستیم."))
 BackHandler(page>0){page--}
 Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal=23.dp),horizontalAlignment=Alignment.CenterHorizontally){
  Row(Modifier.fillMaxWidth().padding(top=17.dp,bottom=24.dp),verticalAlignment=Alignment.CenterVertically){
   Image(painterResource(R.drawable.bunyan_logo),null,Modifier.width(145.dp).height(42.dp));Spacer(Modifier.weight(1f))
   TextButton(onClick={onLang(if(lang=="ps")"fa" else if(lang=="fa")"en" else "ps")}){Text(if(lang=="ps")"پښتو" else if(lang=="fa")"دری" else "English",color=Green)}
   TextButton(onClick=done){Text(tr(lang,"Skip","تېرېدل","رد کردن"),color=Slate)}
  }
  Box(Modifier.fillMaxWidth().height(320.dp).clip(RoundedCornerShape(30.dp)).background(Brush.linearGradient(listOf(Navy,Teal))),contentAlignment=Alignment.Center){
   Wall(Modifier.fillMaxSize(),Mint.copy(alpha=.15f))
   AnimatedContent(page,label="onboard-art"){p->when(p){
    0->Column(horizontalAlignment=Alignment.CenterHorizontally){Image(painterResource(R.drawable.bunyan_app_icon),null,Modifier.size(130.dp));Spacer(Modifier.height(18.dp));Text("BUNYAN  /  CODE",fontFamily=Manrope,color=Mint,letterSpacing=3.sp)}
    1->Column(horizontalAlignment=Alignment.CenterHorizontally){Row(horizontalArrangement=Arrangement.spacedBy(10.dp)){listOf(Icons.Outlined.PhoneAndroid,Icons.Outlined.Language,Icons.Outlined.AutoAwesome,Icons.Outlined.CloudQueue).forEach{ic->Box(Modifier.size(58.dp).clip(RoundedCornerShape(17.dp)).background(Color.White.copy(alpha=.1f)),contentAlignment=Alignment.Center){Icon(ic,null,tint=Mint,modifier=Modifier.size(27.dp))}}};Spacer(Modifier.height(26.dp));Text("WEB  ·  MOBILE  ·  AI  ·  CLOUD",fontFamily=Manrope,color=Mint,fontSize=11.sp)}
    else->Column(horizontalAlignment=Alignment.CenterHorizontally){Box(Modifier.size(125.dp).clip(RoundedCornerShape(30.dp)).background(Mint),contentAlignment=Alignment.Center){Icon(Icons.Outlined.ArrowForward,null,tint=Navy,modifier=Modifier.size(65.dp))};Spacer(Modifier.height(20.dp));Text("LET'S BUILD",fontFamily=Sora,color=Color.White,fontWeight=FontWeight.Bold,fontSize=20.sp)}
   }}
  }
  Spacer(Modifier.height(28.dp));Row(horizontalArrangement=Arrangement.spacedBy(7.dp)){repeat(3){i->Box(Modifier.width(if(i==page)26.dp else 7.dp).height(6.dp).clip(CircleShape).background(if(i==page)Green else Line))}}
  Spacer(Modifier.height(25.dp))
  AnimatedContent(page,label="intro-copy"){p->Column(horizontalAlignment=Alignment.CenterHorizontally){
   Text("0"+(p+1)+"  /  03",fontFamily=Manrope,color=Green,fontSize=11.sp,letterSpacing=2.sp)
   Spacer(Modifier.height(12.dp));Text(titles[p],fontSize=25.sp,lineHeight=35.sp,color=Navy,fontWeight=FontWeight.Bold,textAlign=TextAlign.Center)
   Spacer(Modifier.height(11.dp));Text(bodies[p],fontSize=13.sp,lineHeight=23.sp,color=Slate,textAlign=TextAlign.Center)
  }}
  Spacer(Modifier.height(30.dp))
  Button(onClick={if(page<2)page++ else done()},Modifier.fillMaxWidth().height(56.dp),shape=RoundedCornerShape(17.dp)){Text(if(page==2)tr(lang,"Get started","پیل وکړئ","شروع کنید") else tr(lang,"Continue","دوام ورکړئ","ادامه"),fontWeight=FontWeight.Bold);Spacer(Modifier.width(8.dp));Icon(Icons.Outlined.ArrowForward,null)}
  Spacer(Modifier.height(25.dp))
 }
}

@Composable private fun Auth(lang:String,mode:String,setMode:(String)->Unit,notify:(String)->Unit,success:()->Unit,onGuest:()->Unit){
 var name by rememberSaveable{mutableStateOf("")};var email by rememberSaveable{mutableStateOf("")};var pass by rememberSaveable{mutableStateOf("")};var confirm by rememberSaveable{mutableStateOf("")};var show by remember{mutableStateOf(false)};var agreed by rememberSaveable{mutableStateOf(false)}
 val keyboard=LocalSoftwareKeyboardController.current
 val title=when(mode){"register"->tr(lang,"Create your account","خپل حساب جوړ کړئ","ساخت حساب");"reset"->tr(lang,"Reset password","پاسورډ بېرته تنظیم کړئ","بازیابی گذرواژه");else->tr(lang,"Welcome back.","بېرته ښه راغلاست.","خوش برگشتید.")}
 Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal=22.dp)){
  Row(Modifier.fillMaxWidth().padding(vertical=19.dp),verticalAlignment=Alignment.CenterVertically){Image(painterResource(R.drawable.bunyan_logo),null,Modifier.width(150.dp).height(44.dp));Spacer(Modifier.weight(1f));TextButton(onClick={setMode("login")}){Text(tr(lang,"Close","بندول","بستن"),color=Slate)}}
  Box(Modifier.fillMaxWidth().height(142.dp).clip(RoundedCornerShape(26.dp)).background(Navy)){
   Wall(Modifier.fillMaxSize(),Mint.copy(alpha=.14f))
   Column(Modifier.align(Alignment.CenterStart).padding(20.dp)){Text("BUNYANCODE  /  CLIENT",fontFamily=Manrope,fontSize=9.sp,letterSpacing=1.5.sp,color=Mint);Spacer(Modifier.height(10.dp));Text(tr(lang,"Your work. Your space.","ستاسو کار. ستاسو ځای.","کار شما. فضای شما."),fontSize=21.sp,color=Color.White,fontWeight=FontWeight.Bold)}
   Image(painterResource(R.drawable.bunyan_app_icon),null,Modifier.align(Alignment.CenterEnd).padding(17.dp).size(65.dp))
  }
  Spacer(Modifier.height(24.dp));Text(title,fontSize=26.sp,color=Navy,fontWeight=FontWeight.Bold)
  Spacer(Modifier.height(6.dp));Text(tr(lang,"Sign in to continue to your client space.","خپل حساب ته ننوځئ او د مشتریانو برخې ته دوام ورکړئ.","برای ورود به فضای مشتریان، وارد حساب شوید."),fontSize=12.sp,color=Slate,lineHeight=21.sp)
  Spacer(Modifier.height(22.dp))
  if(mode=="register")AuthField(tr(lang,"Full name","بشپړ نوم","نام کامل"),name,{name=it},KeyboardType.Text)
  AuthField(tr(lang,"Email address","ایمیل پته","آدرس ایمیل"),email,{email=it},KeyboardType.Email)
  if(mode!="reset"){
   Spacer(Modifier.height(12.dp))
   OutlinedTextField(pass,{pass=it},Modifier.fillMaxWidth(),label={Text(tr(lang,"Password","پاسورډ","گذرواژه"))},singleLine=true,visualTransformation=if(show)VisualTransformation.None else PasswordVisualTransformation(),trailingIcon={IconButton(onClick={show=!show}){Icon(if(show)Icons.Outlined.VisibilityOff else Icons.Outlined.Visibility,null,tint=Slate)}},shape=RoundedCornerShape(15.dp),colors=fieldColors())
   if(mode=="register"){Spacer(Modifier.height(12.dp));AuthField(tr(lang,"Confirm password","پاسورډ بیا ولیکئ","تکرار گذرواژه"),confirm,{confirm=it},KeyboardType.Password);Row(verticalAlignment=Alignment.CenterVertically){Checkbox(agreed,{agreed=it},colors=CheckboxDefaults.colors(checkedColor=Green));Text(tr(lang,"I agree to the terms and privacy policy.","له شرایطو او محرمیت پالیسۍ سره موافق یم.","با شرایط و سیاست حریم خصوصی موافقم."),fontSize=10.sp,color=Slate)}}
  }
  Spacer(Modifier.height(18.dp))
  Button(onClick={
   keyboard?.hide()
   when{
    !email.contains("@")||!email.substringAfter("@").contains(".")->notify(tr(lang,"Enter a valid email address.","سمه ایمیل پته ولیکئ.","ایمیل معتبر وارد کنید."))
    mode=="reset"->notify(tr(lang,"Password reset will work after authentication is connected.","د پاسورډ بیا تنظیم د Authentication له نښلولو وروسته فعالېږي.","بازیابی گذرواژه پس از اتصال احراز هویت فعال می‌شود."))
    pass.length<8->notify(tr(lang,"Password must be at least 8 characters.","پاسورډ باید لږ تر لږه ۸ توري ولري.","گذرواژه باید حداقل ۸ نویسه باشد."))
    mode=="register"&&(name.isBlank()||confirm!=pass||!agreed)->notify(tr(lang,"Check your name, password confirmation and agreement.","نوم، د پاسورډ تکرار او موافقه وګورئ.","نام، تکرار گذرواژه و موافقت را بررسی کنید."))
    else->notify(tr(lang,"Authentication is not connected. No account was created or signed in.","د حساب سیستم لا نه دی نښلول شوی؛ حساب نه دی جوړ شوی او نه ننوتل شوي.","احراز هویت هنوز وصل نیست؛ حساب ساخته یا وارد نشدید."))
   }
  },Modifier.fillMaxWidth().height(54.dp),shape=RoundedCornerShape(16.dp)){Text(if(mode=="register")tr(lang,"Create account","حساب جوړ کړئ","ساخت حساب") else if(mode=="reset")tr(lang,"Send reset link","د بیا تنظیم لینک","ارسال لینک بازیابی") else tr(lang,"Sign in","ننوتل","ورود"),fontWeight=FontWeight.Bold);Spacer(Modifier.width(8.dp));Icon(Icons.Outlined.ArrowForward,null)}
  if(mode=="login"){
   Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){HorizontalDivider(Modifier.weight(1f),color=Line);Text("  OR  ",fontSize=10.sp,color=Slate);HorizontalDivider(Modifier.weight(1f),color=Line)}
   OutlinedButton(onClick={notify(tr(lang,"Google Sign-In requires Firebase or another authentication provider. It is not connected yet.","Google ننوتل د Firebase یا بل Authentication خدمت ته اړتیا لري؛ لا نه دی نښلول شوی.","ورود گوگل نیازمند اتصال Firebase یا سرویس دیگر است."))},Modifier.fillMaxWidth().height(52.dp),shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,Line)){Icon(Icons.Outlined.AccountCircle,null);Spacer(Modifier.width(8.dp));Text(tr(lang,"Continue with Google","له Google سره دوام","ادامه با گوگل"))}
   OutlinedButton(onClick=onGuest,modifier=Modifier.fillMaxWidth().height(52.dp),shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,Green),colors=ButtonDefaults.outlinedButtonColors(contentColor=Green)){Icon(Icons.Outlined.Explore,null);Spacer(Modifier.width(8.dp));Text(tr(lang,"Continue as guest","د مېلمه په توګه دوام","ادامه به‌عنوان مهمان"),fontWeight=FontWeight.Bold)}
   TextButton(onClick={setMode("reset")},modifier=Modifier.align(Alignment.End)){Text(tr(lang,"Forgot password?","پاسورډ مو هېر شوی؟","گذرواژه را فراموش کرده‌اید؟"),color=Green)}
  }
  Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.Center,verticalAlignment=Alignment.CenterVertically){Text(if(mode=="register")tr(lang,"Already have an account?","حساب لرئ؟","حساب دارید؟") else tr(lang,"New to BunyanCode?","نوي یاست؟","تازه‌وارد هستید؟"),fontSize=11.sp,color=Slate);TextButton(onClick={setMode(if(mode=="register")"login" else "register")}){Text(if(mode=="register")tr(lang,"Sign in","ننوتل","ورود") else tr(lang,"Create account","حساب جوړ کړئ","ساخت حساب"),color=Green,fontWeight=FontWeight.Bold)}}
  Spacer(Modifier.height(28.dp))
 }
}
@Composable private fun fieldColors()=OutlinedTextFieldDefaults.colors(focusedBorderColor=Green,unfocusedBorderColor=Line,focusedLabelColor=Green)
@Composable private fun AuthField(label:String,value:String,change:(String)->Unit,kb:KeyboardType){
 OutlinedTextField(value,change,Modifier.fillMaxWidth(),label={Text(label)},singleLine=true,keyboardOptions=KeyboardOptions(keyboardType=kb),visualTransformation=if(kb==KeyboardType.Password)PasswordVisualTransformation() else VisualTransformation.None,shape=RoundedCornerShape(15.dp),colors=fieldColors())
}

@Composable private fun Shell(lang:String,setLang:(String)->Unit,tab:String,setTab:(String)->Unit,signOut:()->Unit,notify:(String)->Unit){
 Scaffold(containerColor=Paper,bottomBar={NavigationBar(containerColor=Color.White,tonalElevation=6.dp,windowInsets=WindowInsets.navigationBars){
  listOf(Triple("home",Icons.Outlined.Home,tr(lang,"Home","کور","خانه")),Triple("work",Icons.Outlined.GridView,tr(lang,"Work","پروژې","پروژه‌ها")),Triple("start",Icons.Outlined.AddCircle,tr(lang,"Start","پیل","شروع")),Triple("help",Icons.Outlined.SupportAgent,tr(lang,"Help","مرسته","پشتیبانی")),Triple("account",Icons.Outlined.PersonOutline,tr(lang,"Account","حساب","حساب"))).forEach{(id,ic,label)->NavigationBarItem(selected=tab==id,onClick={setTab(id)},icon={Icon(imageVector=ic,contentDescription=label)},label={Text(label,fontSize=10.sp)},colors=NavigationBarItemDefaults.colors(selectedIconColor=Green,selectedTextColor=Green,indicatorColor=Color(0xFFE4F4EC),unselectedIconColor=Slate,unselectedTextColor=Slate))}
 }}){padding->
  AnimatedContent(tab,Modifier.fillMaxSize().padding(bottom=padding.calculateBottomPadding()),transitionSpec={fadeIn(tween(230))+slideInHorizontally(tween(260)){it/18} togetherWith fadeOut(tween(140))},label="pages"){
   when(it){"home"->Home(lang,{setTab("start")},{setTab("work")},{setTab("help")});"work"->Projects(lang,{setTab("start")});"start"->ProjectForm(lang,notify); "help"->Support(lang,notify);else->Account(lang,setLang,signOut)}
  }
 }
}
@Composable private fun Top(lang:String,tag:String){Row(Modifier.fillMaxWidth().padding(horizontal=19.dp,vertical=13.dp),verticalAlignment=Alignment.CenterVertically){Image(painterResource(R.drawable.bunyan_logo),null,Modifier.width(146.dp).height(42.dp));Spacer(Modifier.weight(1f));Surface(color=Color.White,shape=CircleShape,border=BorderStroke(1.dp,Line)){Row(Modifier.padding(horizontal=10.dp,vertical=7.dp),verticalAlignment=Alignment.CenterVertically){Box(Modifier.size(6.dp).background(Green,CircleShape));Spacer(Modifier.width(7.dp));Text(tag,fontSize=9.sp,color=Slate)}}}}
@Composable private fun Title(k:String,t:String,d:String){Column(Modifier.padding(horizontal=21.dp, vertical=17.dp)){Text(k,fontFamily=Manrope,fontSize=10.sp,color=Green,letterSpacing=1.5.sp,fontWeight=FontWeight.Bold);Spacer(Modifier.height(8.dp));Text(t,fontSize=25.sp,lineHeight=34.sp,color=Navy,fontWeight=FontWeight.Bold);Spacer(Modifier.height(7.dp));Text(d,fontSize=12.sp,lineHeight=21.sp,color=Slate)}}
@Composable private fun Home(lang:String,start:()->Unit,work:()->Unit,help:()->Unit){
 LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=28.dp)){
  item{Top(lang,tr(lang,"DIGITAL STUDIO","ډیجیټلي سټوډیو","استودیوی دیجیتال"))}
  item{Box(Modifier.padding(horizontal=15.dp).fillMaxWidth().heightIn(min=365.dp).clip(RoundedCornerShape(29.dp)).background(Brush.linearGradient(listOf(Navy,Teal,Color(0xFF03414A))))){
   Wall(Modifier.fillMaxSize(),Mint.copy(alpha=.13f))
   Column(Modifier.padding(22.dp)){Row(verticalAlignment=Alignment.CenterVertically){Text("BUNYANCODE  /  TECHNOLOGIES",fontFamily=Manrope,fontSize=9.sp,color=Mint,letterSpacing=1.2.sp);Spacer(Modifier.weight(1f));Icon(Icons.Outlined.Verified,null,tint=Mint)}
    Spacer(Modifier.height(24.dp));Text(tr(lang,"Engineering\nsolid software.","محکم بنیاد،\nهوسا مدیریت","مهندسی\nنرم‌افزار مستحکم"),fontSize=34.sp,lineHeight=43.sp,color=Color.White,fontWeight=FontWeight.Bold)
    Spacer(Modifier.height(12.dp));Text(tr(lang,"Thoughtful design. Reliable engineering. Digital products that move you forward.","هوښیار ډیزاین، باوري انجینري او داسې ډیجیټلي محصولات چې تاسو مخته وړي.","طراحی سنجیده، مهندسی قابل‌اعتماد و محصولات دیجیتال برای پیشرفت شما."),fontSize=13.sp,lineHeight=22.sp,color=Color.White.copy(alpha=.8f))
    Spacer(Modifier.height(23.dp));Button(onClick=start,Modifier.fillMaxWidth().height(54.dp),shape=RoundedCornerShape(16.dp),colors=ButtonDefaults.buttonColors(containerColor=Mint,contentColor=Navy),elevation=ButtonDefaults.buttonElevation(0.dp,pressedElevation=4.dp)){Text(tr(lang,"Start a project","پروژه پیل کړئ","شروع پروژه"),fontWeight=FontWeight.Bold);Spacer(Modifier.width(8.dp));Icon(Icons.Outlined.ArrowForward,null)}
    TextButton(onClick=work,Modifier.align(Alignment.CenterHorizontally)){Text(tr(lang,"Explore our work","زموږ کارونه وګورئ","دیدن خدمات ما"),color=Color.White)}
   }
  }}
  item{Title("01  /  CAPABILITIES",tr(lang,"What we build","موږ څه جوړوو","چه می‌سازیم"),tr(lang,"Solid digital foundations for ambitious ideas.","د لوړو نظریو لپاره کلک ډیجیټلي بنسټونه.","زیرساخت دیجیتال برای ایده‌های بزرگ."))}
  item{Column(Modifier.padding(horizontal=15.dp),verticalArrangement=Arrangement.spacedBy(10.dp)){
   Service("01",Icons.Outlined.PhoneAndroid,tr(lang,"Mobile applications","موبایل اپلېکېشنونه","اپلیکیشن موبایل"),tr(lang,"Android and iOS products built for people.","د خلکو لپاره جوړ شوي Android او iOS اپونه.","محصولات اندروید و iOS برای کاربران."))
   Service("02",Icons.Outlined.Language,tr(lang,"Websites & platforms","وېب‌سایټونه او پلېټفارمونه","وب‌سایت و پلتفرم"),tr(lang,"Modern websites and business systems.","عصري وېب‌سایټونه او سوداګریز سیسټمونه.","وب‌سایت مدرن و سیستم تجاری."))
   Service("03",Icons.Outlined.AutoAwesome,tr(lang,"AI & automation","AI او اتومات","هوش مصنوعی و خودکارسازی"),tr(lang,"Intelligent tools and streamlined workflows.","هوښیار وسایل او منظم کاري بهیرونه.","ابزار هوشمند و گردش‌کار ساده."))
   Service("04",Icons.Outlined.CloudQueue,tr(lang,"Cloud & infrastructure","کلاوډ او زیربنا","ابر و زیرساخت"),tr(lang,"Reliable systems designed to scale.","د پراختیا لپاره باوري سیسټمونه.","سیستم‌های قابل‌اعتماد و مقیاس‌پذیر."))
  }}
  item{Column(Modifier.padding(19.dp).fillMaxWidth().clip(RoundedCornerShape(23.dp)).background(Color(0xFFE7F4EF)).padding(19.dp)){Text("BUILT ON SOLID FOUNDATIONS",fontFamily=Manrope,fontSize=9.sp,color=Green,letterSpacing=1.2.sp);Spacer(Modifier.height(8.dp));Text(tr(lang,"A structure that stands.","یو داسې جوړښت چې ټینګ ولاړ وي.","ساختاری که استوار می‌ماند."),fontSize=19.sp,color=Navy,fontWeight=FontWeight.Bold);Spacer(Modifier.height(6.dp));Text(tr(lang,"Bunyan means a strong structure. We bring that principle to every product we engineer.","بنیان د کلک جوړښت معنا لري؛ موږ دا اصل په هر محصول کې پلي کوو.","بنیان یعنی ساختاری محکم؛ این اصل را در هر محصول پیاده می‌کنیم."),fontSize=12.sp,color=Slate,lineHeight=21.sp)}}
  item{Button(onClick=help,Modifier.padding(horizontal=20.dp).fillMaxWidth().height(50.dp),shape=RoundedCornerShape(15.dp)){Text(tr(lang,"Talk to our team","زموږ له ټیم سره اړیکه","گفتگو با تیم ما"));Icon(Icons.Outlined.ArrowOutward,null,Modifier.padding(start=8.dp))}}
 }
}
@Composable private fun Service(n:String,ic:androidx.compose.ui.graphics.vector.ImageVector,t:String,d:String){
 var open by remember{mutableStateOf(false)}
 Surface(Modifier.fillMaxWidth().animateContentSize().clickable{open=!open},color=Color.White,shape=RoundedCornerShape(20.dp),border=BorderStroke(1.dp,Line)){
  Column(Modifier.padding(15.dp)){Row(verticalAlignment=Alignment.CenterVertically){Box(Modifier.size(47.dp).clip(RoundedCornerShape(14.dp)).background(Color(0xFFE9F5EF)),contentAlignment=Alignment.Center){Icon(ic,null,tint=Green,modifier=Modifier.size(23.dp))};Column(Modifier.weight(1f).padding(horizontal=12.dp)){Text(t,fontSize=14.sp,fontWeight=FontWeight.Bold,color=Navy);Text(d,fontSize=11.sp,color=Slate,lineHeight=17.sp)};Text(n,fontFamily=Manrope,color=Green,fontSize=10.sp)};AnimatedVisibility(open){Text(tr("ps","Tap Start to discuss this service with us.","د دې خدمت په اړه د خبرو لپاره د پیل برخه وکاروئ.","برای گفتگو درباره این خدمت، بخش شروع را باز کنید."),Modifier.padding(top=12.dp),fontSize=11.sp,color=Green)}}
 }
}
@Composable private fun Projects(lang:String,start:()->Unit){
 var filter by rememberSaveable{mutableStateOf("all")}
 LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=25.dp)){
  item{Top(lang,"OUR WORK")};item{Title("02  /  PORTFOLIO",tr(lang,"Made to make a difference.","د اغېز لپاره جوړ شوي.","برای ایجاد تفاوت ساخته شده‌اند."),tr(lang,"Explore our capabilities and tell us what you want to create.","زموږ وړتیاوې وګورئ او خپله نظریه راسره شریکه کړئ.","توانایی‌های ما را ببینید و ایده خود را مطرح کنید."))}
  item{Row(Modifier.horizontalScroll(rememberScrollState()).padding(horizontal=17.dp),horizontalArrangement=Arrangement.spacedBy(8.dp)){listOf("all" to tr(lang,"All","ټولې","همه"),"mobile" to tr(lang,"Mobile","موبایل","موبایل"),"web" to tr(lang,"Web","وېب","وب"),"ai" to "AI").forEach{(k,v)->FilterChip(filter==k,{filter=k},label={Text(v)},colors=FilterChipDefaults.filterChipColors(selectedContainerColor=Color(0xFFE4F4EC),selectedLabelColor=Green))}}}
  item{Column(Modifier.padding(16.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Color.White).padding(22.dp),horizontalAlignment=Alignment.CenterHorizontally){Box(Modifier.size(78.dp).clip(RoundedCornerShape(23.dp)).background(Navy),contentAlignment=Alignment.Center){Icon(Icons.Outlined.Code,null,tint=Mint,modifier=Modifier.size(38.dp))};Spacer(Modifier.height(15.dp));Text(tr(lang,"Built with intention.","په موخه او دقت جوړ شوي.","با هدف و دقت ساخته می‌شوند."),fontSize=18.sp,fontWeight=FontWeight.Bold,color=Navy);Spacer(Modifier.height(8.dp));Text(tr(lang,"Verified case studies are being prepared. We don't display invented projects or results.","د پروژو مستندې بېلګې د چمتو کېدو په حال کې دي؛ خیالي پروژې نه ښیو.","نمونه‌کارهای مستند در حال آماده‌سازی است؛ پروژه ساختگی نمایش نمی‌دهیم."),fontSize=12.sp,color=Slate,lineHeight=21.sp,textAlign=TextAlign.Center);Spacer(Modifier.height(17.dp));Button(onClick=start,shape=RoundedCornerShape(14.dp)){Text(tr(lang,"Discuss your project","د خپلې پروژې په اړه خبرې وکړئ","درباره پروژه گفتگو کنید"));Icon(Icons.Outlined.ArrowForward,null,Modifier.padding(start=7.dp))}}}
 }
}
@Composable private fun ProjectForm(lang:String,notify:(String)->Unit){
 var name by rememberSaveable{mutableStateOf("")};var email by rememberSaveable{mutableStateOf("")};var detail by rememberSaveable{mutableStateOf("")};var budget by rememberSaveable{mutableStateOf("")};var type by rememberSaveable{mutableStateOf("Mobile application")}
 val ctx=LocalContext.current
 LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=25.dp)){
  item{Top(lang,"LET'S BUILD")};item{Title("03  /  NEW PROJECT",tr(lang,"Let's build something solid.","راځئ یو کلک محصول جوړ کړو.","بیایید محصولی ماندگار بسازیم."),tr(lang,"A few details will help our team understand your idea.","څو معلومات راکړئ، څو زموږ ټیم ستاسو پر نظریه پوه شي.","چند جزئیات بدهید تا تیم ما ایده شما را بهتر درک کند."))}
  item{Column(Modifier.padding(horizontal=15.dp).clip(RoundedCornerShape(23.dp)).background(Color.White).padding(17.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
   FormField(tr(lang,"Your name","ستاسو نوم","نام شما"),name,{name=it},tr(lang,"Full name","بشپړ نوم","نام کامل"))
   FormField(tr(lang,"Email address","ایمیل پته","آدرس ایمیل"),email,{email=it},"name@example.com",KeyboardType.Email)
   Text(tr(lang,"Project type","د پروژې ډول","نوع پروژه"),fontWeight=FontWeight.Bold,fontSize=12.sp,color=Navy)
   listOf("Mobile application","Website / Web system","AI & Automation","Custom software","Other").forEach{opt->Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(if(type==opt)Color(0xFFEAF6F0) else Paper).clickable{type=opt}.padding(horizontal=9.dp,vertical=2.dp),verticalAlignment=Alignment.CenterVertically){RadioButton(type==opt,{type=opt},colors=RadioButtonDefaults.colors(selectedColor=Green));Text(opt,fontSize=12.sp,color=Ink)}}
   OutlinedTextField(detail,{detail=it},Modifier.fillMaxWidth(),label={Text(tr(lang,"Project details","د پروژې جزییات","جزئیات پروژه"))},placeholder={Text(tr(lang,"What should it do?","څه کار باید وکړي؟","چه کاری باید انجام دهد؟"))},minLines=4,shape=RoundedCornerShape(15.dp),colors=fieldColors())
   FormField(tr(lang,"Budget (optional)","بودجه (اختیاري)","بودجه (اختیاری)"),budget,{budget=it},tr(lang,"Estimated range","اټکلي اندازه","محدوده تقریبی"))
   Button(onClick={
    if(name.isBlank()||!email.contains("@")||detail.isBlank())notify(tr(lang,"Complete your name, valid email and project details.","نوم، سمه ایمیل پته او د پروژې جزییات بشپړ کړئ.","نام، ایمیل معتبر و جزئیات پروژه را تکمیل کنید."))
    else{val sub=Uri.encode("BunyanCode project enquiry - "+type);val body=Uri.encode("Name: "+name+"\nEmail: "+email+"\nProject: "+type+"\nBudget: "+budget+"\n\nDetails:\n"+detail);runCatching{ctx.startActivity(Intent(Intent.ACTION_SENDTO,Uri.parse("mailto:BunyanCodes@gmail.com?subject="+sub+"&body="+body)))}.onFailure{notify("No email app is available.")}}
   },Modifier.fillMaxWidth().height(53.dp),shape=RoundedCornerShape(15.dp)){Icon(Icons.Outlined.Send,null);Spacer(Modifier.width(8.dp));Text(tr(lang,"Continue by email","د ایمیل له لارې دوام","ادامه از طریق ایمیل"),fontWeight=FontWeight.Bold)}
   Text(tr(lang,"Your email app opens with the request prepared. Nothing is sent until you press Send.","ستاسو ایمیل اپ له چمتو پیغام سره پرانیستل کېږي؛ تر Send وهلو مخکې څه نه لېږل کېږي.","ایمیل با متن آماده باز می‌شود؛ تا فشردن ارسال، چیزی فرستاده نمی‌شود."),fontSize=10.sp,color=Slate,lineHeight=16.sp)
  }}
 }
}
@Composable private fun FormField(label:String,value:String,onChange:(String)->Unit,hint:String,kb:KeyboardType=KeyboardType.Text){OutlinedTextField(value,onChange,Modifier.fillMaxWidth(),label={Text(label,fontSize=12.sp)},placeholder={Text(hint,fontSize=12.sp)},singleLine=true,keyboardOptions=KeyboardOptions(keyboardType=kb),shape=RoundedCornerShape(15.dp),colors=fieldColors())}

@Composable private fun Support(lang:String,notify:(String)->Unit){
 val ctx=LocalContext.current;var open by rememberSaveable{mutableIntStateOf(-1)}
 val faq=listOf(tr(lang,"How do I start a project?","څنګه پروژه پیل کړم؟","چگونه پروژه را آغاز کنم؟") to tr(lang,"Open Start, complete the form and continue through your email app.","د پیل برخه خلاصه کړئ، فورمه بشپړه او د ایمیل له لارې دوام ورکړئ.","فرم بخش شروع را تکمیل و از طریق ایمیل ادامه دهید."),tr(lang,"Which services do you offer?","کوم خدمتونه وړاندې کوئ؟","چه خدماتی ارائه می‌کنید؟") to tr(lang,"Mobile apps, websites, AI automation and cloud infrastructure.","موبایل اپونه، وېب‌سایټونه، AI اتومات او کلاوډ زیربنا.","اپلیکیشن موبایل، وب‌سایت، هوش مصنوعی و زیرساخت ابری."),tr(lang,"How can I reach the team?","له ټیم سره څنګه اړیکه ونیسم؟","چگونه با تیم تماس بگیرم؟") to "BunyanCodes@gmail.com")
 LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=25.dp)){
  item{Top(lang,"WE'RE HERE")};item{Title("04  /  SUPPORT",tr(lang,"Let's talk.","راځئ خبرې وکړو.","گفتگو کنیم."),tr(lang,"Clear answers and a direct line to our team.","روښانه ځوابونه او زموږ له ټیم سره مستقیمه اړیکه.","پاسخ روشن و ارتباط مستقیم با تیم ما."))}
  item{Column(Modifier.padding(horizontal=15.dp),verticalArrangement=Arrangement.spacedBy(10.dp)){
   Contact(Icons.Outlined.Email,"Email","BunyanCodes@gmail.com",tr(lang,"Project enquiries and collaboration","د پروژو او همکارۍ اړیکې","درخواست پروژه و همکاری")){runCatching{ctx.startActivity(Intent(Intent.ACTION_SENDTO,Uri.parse("mailto:BunyanCodes@gmail.com")))}.onFailure{notify("Email app not found")}}
   Contact(Icons.Outlined.Language,"Website","bunyan.codes",tr(lang,"Discover BunyanCode online","بنیان‌کوډ په وېب کې وګورئ","بنیان‌کد را در وب ببینید")){runCatching{ctx.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse("https://bunyan.codes")))}.onFailure{notify("Unable to open website")}}
  }}
  item{Title("QUICK ANSWERS",tr(lang,"Frequently asked","ډېرې پوښتل کېدونکې پوښتنې","پرسش‌های متداول"),tr(lang,"Tap a question to reveal the answer.","د ځواب لیدلو لپاره پوښتنه کېکاږئ.","برای دیدن پاسخ، پرسش را لمس کنید."))}
  faq.forEachIndexed{i,p->item{Surface(Modifier.padding(horizontal=15.dp,vertical=5.dp).fillMaxWidth().animateContentSize().clickable{open=if(open==i)-1 else i},color=Color.White,shape=RoundedCornerShape(16.dp),border=BorderStroke(1.dp,Line)){Column(Modifier.padding(16.dp)){Row(verticalAlignment=Alignment.CenterVertically){Text(p.first,Modifier.weight(1f),fontSize=12.sp,color=Navy,fontWeight=FontWeight.SemiBold);Icon(if(open==i)Icons.Outlined.ExpandLess else Icons.Outlined.ExpandMore,null,tint=Green)};AnimatedVisibility(open==i){Text(p.second,Modifier.padding(top=10.dp),fontSize=12.sp,color=Slate,lineHeight=20.sp)}}}}}
 }
}
@Composable private fun Contact(ic:androidx.compose.ui.graphics.vector.ImageVector,title:String,value:String,desc:String,click:()->Unit){Surface(Modifier.fillMaxWidth().clickable(onClick=click),color=Color.White,shape=RoundedCornerShape(18.dp),border=BorderStroke(1.dp,Line)){Row(Modifier.padding(16.dp),verticalAlignment=Alignment.CenterVertically){Box(Modifier.size(44.dp).clip(RoundedCornerShape(14.dp)).background(Color(0xFFEAF6F0)),contentAlignment=Alignment.Center){Icon(ic,null,tint=Green)};Column(Modifier.weight(1f).padding(horizontal=12.dp)){Text(title,fontSize=13.sp,color=Navy,fontWeight=FontWeight.Bold);Text(value,fontSize=12.sp,color=Green);Text(desc,fontSize=10.sp,color=Slate)};Icon(Icons.Outlined.ArrowOutward,null,tint=Slate)}}}

@Composable private fun Account(lang:String,setLang:(String)->Unit,signOut:()->Unit){
 var admin by rememberSaveable{mutableStateOf(false)}
 LazyColumn(Modifier.fillMaxSize(),contentPadding=PaddingValues(bottom=25.dp)){
  item{Top(lang,"YOUR SPACE")}
  item{Box(Modifier.padding(horizontal=15.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Brush.linearGradient(listOf(Navy,Teal)))){Wall(Modifier.fillMaxSize(),Mint.copy(alpha=.12f));Row(Modifier.padding(19.dp),verticalAlignment=Alignment.CenterVertically){Image(painterResource(R.drawable.bunyan_app_icon),null,Modifier.size(55.dp).clip(RoundedCornerShape(16.dp)));Column(Modifier.weight(1f).padding(horizontal=13.dp)){Text(tr(lang,"Your BunyanCode space","ستاسو د بنیان‌کوډ حساب","فضای بنیان‌کد شما"),fontSize=16.sp,fontWeight=FontWeight.Bold,color=Color.White);Text(tr(lang,"Manage your preferences and account.","خپل تنظیمات او حساب مدیریت کړئ.","تنظیمات و حساب خود را مدیریت کنید."),fontSize=10.sp,color=Color.White.copy(alpha=.75f))}}}}
  item{Title("PREFERENCES",tr(lang,"Make it yours.","خپل تنظیمات وټاکئ.","شخصی‌سازی کنید."),tr(lang,"Choose your language and app preferences.","د اپ ژبه او تنظیمات وټاکئ.","زبان و تنظیمات برنامه را انتخاب کنید."))}
  item{Column(Modifier.padding(horizontal=15.dp),verticalArrangement=Arrangement.spacedBy(11.dp)){
   Surface(color=Color.White,shape=RoundedCornerShape(18.dp),border=BorderStroke(1.dp,Line)){Column(Modifier.padding(16.dp)){Row(verticalAlignment=Alignment.CenterVertically){Icon(Icons.Outlined.Language,null,tint=Green);Text(tr(lang,"App language","د اپ ژبه","زبان برنامه"),Modifier.padding(horizontal=10.dp),fontWeight=FontWeight.Bold,color=Navy)};Spacer(Modifier.height(10.dp));Row(horizontalArrangement=Arrangement.spacedBy(7.dp)){listOf("ps" to "پښتو","fa" to "دری","en" to "English").forEach{(c,t)->FilterChip(lang==c,{setLang(c)},label={Text(t)},colors=FilterChipDefaults.filterChipColors(selectedContainerColor=Color(0xFFE5F4ED),selectedLabelColor=Green))}}}}
   Surface(color=Color.White,shape=RoundedCornerShape(18.dp),border=BorderStroke(1.dp,Line)){Column(Modifier.padding(16.dp)){Row(verticalAlignment=Alignment.CenterVertically){Icon(Icons.Outlined.AdminPanelSettings,null,tint=Green);Column(Modifier.weight(1f).padding(horizontal=10.dp)){Text(tr(lang,"Admin preview","د اډمین مخکتنه","پیش‌نمایش مدیر"),fontWeight=FontWeight.Bold,color=Navy);Text(tr(lang,"Local preview only; not secure admin access.","یوازې محلي مخکتنه ده، خوندي اډمین لاسرسی نه دی.","فقط پیش‌نمایش محلی است، دسترسی امن مدیر نیست."),fontSize=10.sp,color=Slate)};Switch(admin,{admin=it})};AnimatedVisibility(admin){Column(Modifier.padding(top=10.dp)){HorizontalDivider(color=Line);listOf("Project enquiries","Client records","Support messages","Published work").forEach{Text(it,Modifier.padding(vertical=7.dp),fontSize=12.sp,color=Slate)}}}}}
   Surface(color=Color.White,shape=RoundedCornerShape(18.dp),border=BorderStroke(1.dp,Line)){Column(Modifier.padding(16.dp)){Text(tr(lang,"About BunyanCode","د بنیان‌کوډ په اړه","درباره بنیان‌کد"),fontWeight=FontWeight.Bold,color=Navy);Spacer(Modifier.height(6.dp));Text("Engineering solid software.\nمحکم بنیاد، هوسا مدیریت",fontSize=12.sp,color=Slate,lineHeight=21.sp);Text("BunyanCode Technologies  •  UI v2.0",fontSize=10.sp,color=Green)}}
   OutlinedButton(onClick=signOut,Modifier.fillMaxWidth().height(50.dp),shape=RoundedCornerShape(15.dp),border=BorderStroke(1.dp,Line)){Icon(Icons.Outlined.Logout,null);Spacer(Modifier.width(8.dp));Text(tr(lang,"Sign out","وتل","خروج"))}
  }}
 }
}
