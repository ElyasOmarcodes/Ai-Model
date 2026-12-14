plugins {
    id("com.android.library")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.aljawhar.template"
    compileSdk = 35
    defaultConfig {
        minSdk = 24
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    testOptions {
        unitTests.isIncludeAndroidResources = true
        unitTests.all {
            it.systemProperty("aljawhar.renderDir", System.getProperty("aljawhar.renderDir") ?: "build/aljawhar-render")
            System.getProperty("aljawhar.photo")?.let { p -> it.systemProperty("aljawhar.photo", p) }
            it.maxHeapSize = "3g"
            // Optional: use a pre-downloaded android-all jar (offline Robolectric)
            System.getProperty("robolectric.dependency.dir")?.let { d ->
                it.systemProperty("robolectric.dependency.dir", d)
                it.systemProperty("robolectric.offline", "true")
            }
        }
    }
}

dependencies {
    implementation("androidx.annotation:annotation:1.9.1")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.14.1")
    testImplementation("androidx.test:core:1.6.1")
}
