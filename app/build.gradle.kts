plugins {
    id("com.android.application")
}

android {
    // замените на свой идентификатор пакета ДО первого релиза (потом это уже другое приложение)
    namespace = "com.example.bauhausperpetual"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.example.bauhausperpetual"
        minSdk = 36
        targetSdk = 36
        versionCode = 1
        versionName = "1.0.0"
    }

    val ksPath = System.getenv("BP_KEYSTORE")
    signingConfigs {
        if (ksPath != null) {
            create("release") {
                storeFile = file(ksPath)
                storePassword = System.getenv("BP_KS_PASS")
                keyAlias = System.getenv("BP_KEY_ALIAS") ?: "bauhaus"
                keyPassword = System.getenv("BP_KS_PASS")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            if (ksPath != null) signingConfig = signingConfigs.getByName("release")
        }
    }
}
