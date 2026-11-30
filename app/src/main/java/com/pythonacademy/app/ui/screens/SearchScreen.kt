package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.text.input.ImeAction
import androidx.navigation.NavHostController
import com.pythonacademy.app.domain.CourseSearch
import com.pythonacademy.app.domain.SearchHit
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.components.Text
import com.pythonacademy.app.ui.navigation.Routes

@Composable
fun SearchScreen(vm: AppViewModel, nav: NavHostController) {
    val course by vm.course.collectAsState()
    val c = course ?: return Loading()
    var query by rememberSaveable { mutableStateOf("") }
    val hits = remember(query, c) { CourseSearch.search(c, query) }
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Поиск по курсу", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            OutlinedTextField(
                query, { query = it }, singleLine = true,
                modifier = Modifier.fillMaxWidth().focusRequester(focus),
                leadingIcon = { Icon(Icons.Default.Search, null) },
                placeholder = { Text("Например: срезы, f-строка, append") },
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
            )
            when {
                query.trim().length < 2 -> Text("Введите хотя бы 2 символа. Ищу по урокам, конспектам и задачам — без интернета.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                hits.isEmpty() -> Text("Ничего не найдено. Попробуйте другое слово.", style = MaterialTheme.typography.bodyMedium)
                else -> Text("Найдено: ${hits.size}", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            hits.forEach { h ->
                SectionCard(onClick = {
                    nav.navigate(
                        when (h.kind) {
                            SearchHit.Kind.LESSON -> Routes.theory(h.lessonId)
                            SearchHit.Kind.NOTE -> Routes.note(h.lessonId)
                            SearchHit.Kind.TASK -> Routes.task(h.taskId!!)
                        },
                    )
                }) {
                    Text(h.subtitle, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                    Text(h.title, style = MaterialTheme.typography.titleMedium)
                    if (h.snippet.isNotBlank()) Text(h.snippet, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 3)
                }
            }
        }
    }
}
