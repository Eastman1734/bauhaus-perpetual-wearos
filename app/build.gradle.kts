plugins {
    id("com.android.application")
}

android {
    // замените на свой идентификатор пакета
    namespace = "com.example.bauhausperpetual"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.example.bauhausperpetual"
        minSdk = 36
        targetSdk = 36
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
}
