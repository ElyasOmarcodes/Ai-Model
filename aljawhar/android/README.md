# الجوهر: د پوسټ قالب د Android لپاره (Kotlin + XML)

دا ډیزاین په Android کې په بشپړ ډول بیا جوړ شوی دی:
- ټول ګرافیک (شالید، نقشه، لوګو، چوکاټ، لاندې پټۍ، لینکونه) **VectorDrawable (XML)** دي، نو په هره اندازه تېره ښکاري.
- انځور او سرلیک عادي Views دي، چې د Kotlin یا XML له لارې بدلېږي.
- هر عنصر د اصلي ډیزاین په 1024×1280 ګرډ کې ځای پر ځای شوی، نو شکل یې په هره اندازه دقیق پاتې کېږي.

## جوړښت

```
aljawhar-template/                      ← library module (دا خپل اپلیکیشن ته کاپي کړئ)
  src/main/java/com/aljawhar/template/AljawharPostView.kt
  src/main/res/layout/aljawhar_post_view.xml
  src/main/res/drawable/aljawhar_post_base.xml      ← د انځور لاندې ټول ګرافیک
  src/main/res/drawable/aljawhar_post_overlay.xml   ← نارنجي ګوټې (د انځور پر سر)
  src/main/res/drawable/aljawhar_logo_blue.xml      ← لوګو (آبي)
  src/main/res/drawable/aljawhar_logo_white.xml     ← لوګو (سپینه)
  src/main/res/font/almarai_extrabold.ttf           ← د سرلیک فونټ
  src/main/res/values/aljawhar_colors.xml
  src/test/.../AljawharPostViewRenderTest.kt        ← Robolectric ازمویښت (انځور رسموي)
sample-app/                             ← د کارونې بېلګه (MainActivity)
```

## خپل اپلیکیشن ته ورزیاتول

1. د `aljawhar-template` فولډر د خپلې پروژې ریښې ته کاپي کړئ.
2. په `settings.gradle.kts` کې: `include(":aljawhar-template")`
3. د اپلیکیشن په `build.gradle.kts` کې: `implementation(project(":aljawhar-template"))`
4. minSdk باید 24 یا لوړ وي.

## کارونه

XML:
```xml
<com.aljawhar.template.AljawharPostView
    android:id="@+id/post"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    app:postTitle="تصعيد جديد في غزة\nوالمفاوضات تواجه مأزقا جديداً"
    app:postPhoto="@drawable/my_photo" />
```

Kotlin:
```kotlin
val post = findViewById<AljawharPostView>(R.id.post)
post.title = "عنوان الخبر"            // "\n" د کرښې د ماتولو لپاره؛ اوږد سرلیک پخپله دوه کرښې کېږي
post.setPhoto(bitmap)                  // یا setPhoto(uri) / setPhotoResource(R.drawable.x)
// Glide/Coil:  Glide.with(this).load(url).into(post.photoImageView)

val png: Bitmap = post.renderBitmap(2160)   // 2160×2700 PNG د خوندي کولو یا شریکولو لپاره
```

- View تل د 4:5 نسبت ساتي: پلنوالی یې اندازه ټاکي، او لوړوالی ترې پخپله جوړېږي.
- انځور د `centerCrop` په ډول چوکاټ ډکوي.
- سرلیک تر ټولو زیات دوه کرښې دی، په منځ کې ځای نیسي، او فونټ یې Almarai ExtraBold او رنګ یې #0A3F86 دی. که یوه کرښه وي، د دواړو کرښو په منځ کې ښکاري.

## Build او ازمویښت

```
./gradlew :sample-app:assembleDebug
./gradlew :aljawhar-template:testDebugUnitTest
```
ازمویښت View په Robolectric (native graphics) کې رسموي، او PNG یې په `aljawhar-template/build/aljawhar-render/` کې خوندي کوي.
