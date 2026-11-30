package com.pythonacademy.app.ui.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.ime
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Code
import androidx.compose.material.icons.filled.EditNote
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.automirrored.filled.MenuBook
import androidx.compose.material.icons.filled.Person
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import com.pythonacademy.app.ui.components.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.screens.AchievementsScreen
import com.pythonacademy.app.ui.screens.CourseScreen
import com.pythonacademy.app.ui.screens.EditorScreen
import com.pythonacademy.app.ui.screens.HomeScreen
import com.pythonacademy.app.ui.screens.LessonScreen
import com.pythonacademy.app.ui.screens.NoteScreen
import com.pythonacademy.app.ui.screens.NotesScreen
import com.pythonacademy.app.ui.screens.OnboardingScreen
import com.pythonacademy.app.ui.screens.PracticeScreen
import com.pythonacademy.app.ui.screens.ProfileScreen
import com.pythonacademy.app.ui.screens.QuizResultScreen
import com.pythonacademy.app.ui.screens.QuizScreen
import com.pythonacademy.app.ui.screens.ResourcesScreen
import com.pythonacademy.app.ui.screens.ReviewScreen
import com.pythonacademy.app.ui.screens.SearchScreen
import com.pythonacademy.app.ui.screens.SettingsScreen
import com.pythonacademy.app.ui.screens.StatsScreen
import com.pythonacademy.app.ui.screens.StreakScreen
import com.pythonacademy.app.ui.screens.TaskScreen
import com.pythonacademy.app.ui.screens.TheoryScreen
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.withTimeoutOrNull

object Routes {
    const val ONBOARDING = "onboarding"
    const val HOME = "home"
    const val COURSE = "course"
    const val NOTES = "notes"
    const val EDITOR = "editor"
    const val PROFILE = "profile"
    const val STATS = "stats"
    const val ACHIEVEMENTS = "achievements"
    const val STREAK = "streak"
    const val SETTINGS = "settings"
    const val RESOURCES = "resources"
    const val REVIEW = "review"
    const val SEARCH = "search"
    fun lesson(id: String) = "lesson/$id"
    fun theory(id: String) = "theory/$id"
    fun note(id: String) = "note/$id"
    fun practice(id: String) = "practice/$id"
    fun task(id: String) = "task/$id"
    fun quiz(id: String) = "quiz/$id"
    fun quizResult(id: Long) = "quizResult/$id"
}

private data class Tab(val route: String, val label: String, val icon: ImageVector)

private val tabs = listOf(
    Tab(Routes.HOME, "Главная", Icons.Default.Home),
    Tab(Routes.COURSE, "Курс", Icons.AutoMirrored.Filled.MenuBook),
    Tab(Routes.NOTES, "Конспекты", Icons.Default.EditNote),
    Tab(Routes.EDITOR, "Редактор", Icons.Default.Code),
    Tab(Routes.PROFILE, "Профиль", Icons.Default.Person),
)

/** Действие из виджета, уведомления или ссылки pythonacademy://… */
sealed interface DeepLink {
    data object Continue : DeepLink
    data object Daily : DeepLink
    data object Note : DeepLink
    data object Streak : DeepLink
    data class Lesson(val id: String) : DeepLink
}

@Composable
fun AppRoot(vm: AppViewModel, deepLinks: Flow<DeepLink>) {
    val settings by vm.settings.collectAsState()
    val s = settings ?: return Loading()
    val nav = rememberNavController()
    val start = remember { if (s.onboardingDone) Routes.HOME else Routes.ONBOARDING }
    val snackbar = remember { SnackbarHostState() }
    val backStack by nav.currentBackStackEntryAsState()
    val route = backStack?.destination?.route

    LaunchedEffect(Unit) {
        vm.rewards.collect { r ->
            val parts = buildList {
                if (r.xp > 0) add("+${r.xp} XP")
                if (r.lessonCompleted) add("урок пройден")
                if (r.dailyTaskDone) add("задание дня выполнено")
                r.streakMilestone?.let { add("серия $it 🔥") }
                r.newAchievements.forEach { add("достижение «${it.title}» ${it.emoji}") }
            }
            if (parts.isNotEmpty()) snackbar.showSnackbar(parts.joinToString(" • "))
        }
    }
    LaunchedEffect(s.onboardingDone) {
        deepLinks.collect { link -> if (s.onboardingDone) handleDeepLink(nav, vm, link) }
    }

    Scaffold(
        // Клавиатура не перекрывает кнопки «Запустить» и «Проверить».
        contentWindowInsets = androidx.compose.material3.ScaffoldDefaults.contentWindowInsets
            .union(androidx.compose.foundation.layout.WindowInsets.ime),
        snackbarHost = {
            SnackbarHost(snackbar) { data ->
                // Своя плашка, чтобы эмодзи наград рисовались картинками Fluent 3D.
                androidx.compose.material3.Snackbar(shape = androidx.compose.material3.MaterialTheme.shapes.medium) { Text(data.visuals.message) }
            }
        },
        bottomBar = {
            if (tabs.any { it.route == route }) {
                NavigationBar {
                    tabs.forEach { t ->
                        NavigationBarItem(
                            selected = route == t.route,
                            onClick = {
                                nav.navigate(t.route) {
                                    popUpTo(nav.graph.findStartDestination().id) { saveState = true }
                                    launchSingleTop = true
                                    restoreState = true
                                }
                            },
                            icon = { Icon(t.icon, contentDescription = t.label) },
                            label = { Text(t.label, maxLines = 1) },
                        )
                    }
                }
            }
        },
    ) { padding ->
        NavHost(
            navController = nav,
            startDestination = start,
            modifier = Modifier.padding(padding),
        ) {
            composable(Routes.ONBOARDING) {
                OnboardingScreen(vm) { nav.navigate(Routes.HOME) { popUpTo(Routes.ONBOARDING) { inclusive = true } } }
            }
            composable(Routes.HOME) { HomeScreen(vm, nav) }
            composable(Routes.COURSE) { CourseScreen(vm, nav) }
            composable(Routes.NOTES) { NotesScreen(vm, nav) }
            composable(Routes.EDITOR) { EditorScreen(vm) }
            composable(Routes.PROFILE) { ProfileScreen(vm, nav) }
            composable(Routes.STATS) { StatsScreen(vm, nav) }
            composable(Routes.ACHIEVEMENTS) { AchievementsScreen(vm, nav) }
            composable(Routes.STREAK) { StreakScreen(vm, nav) }
            composable(Routes.SETTINGS) { SettingsScreen(vm, nav) }
            composable(Routes.RESOURCES) { ResourcesScreen(vm, nav) }
            composable(Routes.REVIEW) { ReviewScreen(vm, nav) }
            composable(Routes.SEARCH) { SearchScreen(vm, nav) }
            composable("lesson/{id}", listOf(navArgument("id") { type = NavType.StringType })) {
                LessonScreen(vm, nav, it.arguments!!.getString("id")!!)
            }
            composable("theory/{id}", listOf(navArgument("id") { type = NavType.StringType })) {
                TheoryScreen(vm, nav, it.arguments!!.getString("id")!!)
            }
            composable("note/{id}", listOf(navArgument("id") { type = NavType.StringType })) {
                NoteScreen(vm, nav, it.arguments!!.getString("id")!!)
            }
            composable("practice/{id}", listOf(navArgument("id") { type = NavType.StringType })) {
                PracticeScreen(vm, nav, it.arguments!!.getString("id")!!)
            }
            composable("task/{id}", listOf(navArgument("id") { type = NavType.StringType })) {
                TaskScreen(vm, nav, it.arguments!!.getString("id")!!)
            }
            composable("quiz/{id}", listOf(navArgument("id") { type = NavType.StringType })) {
                QuizScreen(vm, nav, it.arguments!!.getString("id")!!)
            }
            composable("quizResult/{id}", listOf(navArgument("id") { type = NavType.LongType })) {
                QuizResultScreen(vm, nav, it.arguments!!.getLong("id"))
            }
        }
    }
}

private suspend fun handleDeepLink(nav: NavHostController, vm: AppViewModel, link: DeepLink) {
    val summary = withTimeoutOrNull(30_000) { vm.summary.filterNotNull().first() }
    val daily = if (link == DeepLink.Daily) withTimeoutOrNull(30_000) { vm.daily.filterNotNull().first() } else null
    val target = when (link) {
        DeepLink.Continue -> summary?.currentLesson?.id?.let { Routes.lesson(it) } ?: Routes.COURSE
        DeepLink.Daily -> daily?.task?.id?.let { Routes.task(it) } ?: Routes.HOME
        DeepLink.Note -> summary?.currentLesson?.id?.let { Routes.note(it) } ?: Routes.NOTES
        DeepLink.Streak -> Routes.STREAK
        is DeepLink.Lesson -> Routes.lesson(link.id)
    }
    nav.navigate(target) { launchSingleTop = true }
}
