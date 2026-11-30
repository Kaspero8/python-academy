package com.pythonacademy.app

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.test.onAllNodesWithContentDescription
import com.pythonacademy.app.data.python.PyError
import com.pythonacademy.app.ui.components.CodeEditor
import com.pythonacademy.app.ui.components.OutputBlock
import com.pythonacademy.app.ui.components.Text
import com.pythonacademy.app.ui.screens.WeekStrip
import com.pythonacademy.app.ui.theme.PythonAcademyTheme
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** Тесты интерфейса: компоненты рисуются и реагируют на действия пользователя. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = android.app.Application::class)
class UiComponentsTest {
    @get:Rule val rule = createComposeRule()

    @Test fun editorAutoClosesBracketWhileTyping() {
        var latest = ""
        rule.setContent {
            PythonAcademyTheme {
                var v by remember { mutableStateOf(TextFieldValue("")) }
                CodeEditor(v, { v = it; latest = it.text })
            }
        }
        val field = rule.onNode(androidx.compose.ui.test.hasSetTextAction())
        field.performTextInput("print")
        field.performTextInput("(")
        rule.waitForIdle()
        assertEquals("print()", latest)
    }

    @Test fun emojiAreDrawnAsFluentImages() {
        rule.setContent { PythonAcademyTheme { Text("Серия 🔥 продлена ✅") } }
        // Эмодзи заменены картинками с описанием, а текст вокруг остаётся текстом.
        rule.onNodeWithContentDescription("🔥", useUnmergedTree = true).assertExists()
        rule.onNodeWithContentDescription("✅", useUnmergedTree = true).assertExists()
        rule.onNodeWithText("Серия", substring = true).assertIsDisplayed()
    }

    @Test fun consoleShowsInputFieldWhileProgramWaits() {
        var sent = ""
        rule.setContent {
            PythonAcademyTheme {
                OutputBlock("Как вас зовут? ", null, running = true, inputSlot = {
                    androidx.compose.material3.Button(onClick = { sent = "Аня" }) { Text("Отправить") }
                })
            }
        }
        rule.onNodeWithText("Как вас зовут?", substring = true).assertIsDisplayed()
        rule.onNodeWithText("выполняется…").assertIsDisplayed()
        rule.onNodeWithText("Отправить").performClick()
        assertEquals("Аня", sent)
    }

    @Test fun errorExplanationIsShown() {
        rule.setContent {
            PythonAcademyTheme {
                OutputBlock("", PyError("NameError", "name 'x' is not defined", 2, "Traceback…", "Используется имя, которое ещё не создано."))
            }
        }
        rule.onNodeWithText("Что случилось (строка 2)").assertIsDisplayed()
        rule.onNodeWithText("Используется имя, которое ещё не создано.").assertIsDisplayed()
    }

    @Test fun weekStripMarksActiveDaysWithFire() {
        val today = 20_000L // четверг
        rule.setContent { PythonAcademyTheme { WeekStrip(today, setOf(today - 1, today - 2), emptySet()) } }
        rule.onNodeWithText("Пн").assertIsDisplayed()
        assertEquals(2, rule.onAllNodesWithContentDescription("🔥", useUnmergedTree = true).fetchSemanticsNodes().size + 0)
    }
}
