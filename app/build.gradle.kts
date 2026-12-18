plugins {
    id("com.android.application")
}

android {
    // замените на свой идентификатор пакета
    namespace = "com.example.bauhausperpetual"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.example.bauhausperpetual"
        minSdk = 33
        targetSdk = 34
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
}
