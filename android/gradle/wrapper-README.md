# Gradle wrapper

`gradle-wrapper.jar` is a binary and is not included. Generate it once:

- Android Studio: open `android/`, let it sync (it creates the wrapper), or
- Terminal with Gradle installed: `cd android && gradle wrapper --gradle-version 8.9`

Then commit `gradlew`, `gradlew.bat` and `gradle/wrapper/`. CI needs them.
