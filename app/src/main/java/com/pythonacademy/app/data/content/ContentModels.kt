package com.pythonacademy.app.data.content

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class CourseIndex(val version: Int, val levels: List<LevelRef>, val format: Int = 1)

@Serializable
data class LevelRef(val id: Int, val title: String, val file: String, val lessons: Int)

@Serializable
data class Level(
    val id: Int,
    val title: String,
    val description: String = "",
    val lessons: List<Lesson>,
)

@Serializable
data class Lesson(
    val id: String,
    val title: String,
    val minutes: Int = 15,
    val summary: String = "",
    val isProject: Boolean = false,
    val theory: String,
    val examples: List<CodeExample> = emptyList(),
    val note: Note,
    val tasks: List<PracticeTask> = emptyList(),
    val quiz: List<QuizQuestion> = emptyList(),
    val sources: List<Source> = emptyList(),
) {
    /** Номер уровня берётся из id урока: "l3_05" → 3. */
    val levelId: Int get() = id.substringAfter('l').substringBefore('_').toIntOrNull() ?: 0
}

@Serializable
data class CodeExample(
    val title: String,
    val code: String,
    val lines: List<String> = emptyList(),
    val output: String = "",
    val why: String = "",
    val stdin: String = "",
    val noRun: Boolean = false,
    val allowError: Boolean = false,
)

@Serializable
data class Note(
    val title: String,
    val definition: String,
    val rules: List<String> = emptyList(),
    val syntax: String = "",
    val code: String = "",
    val output: String = "",
    val remarks: List<String> = emptyList(),
    val stdin: String = "",
)

@Serializable
data class TestCase(
    val stdin: String = "",
    val expected: String? = null,
    @SerialName("assert") val assertCode: String? = null,
    val hidden: Boolean = false,
    val allowError: Boolean = false,
)

@Serializable
data class PracticeTask(
    val id: String,
    val difficulty: String,
    val kind: String,
    val title: String,
    val prompt: String,
    val starter: String = "",
    val hints: List<String> = emptyList(),
    val solution: String = "",
    val explanation: String = "",
    val tests: List<TestCase> = emptyList(),
    /** Для заданий «предскажи вывод»: правильный ответ. */
    val answer: String? = null,
    val code: String? = null,
    val stdin: String = "",
) {
    val isPredict: Boolean get() = kind == "predict"
}

@Serializable
data class QuizQuestion(
    val type: String,
    val question: String,
    val code: String? = null,
    val options: List<String> = emptyList(),
    val correct: Int = -1,
    val answer: String? = null,
    val explanation: String = "",
    val verify: Boolean = true,
) {
    val isText: Boolean get() = type == "text"
}

@Serializable
data class Source(val title: String, val url: String, val license: String = "")

object Difficulty {
    const val EASY = "easy"
    const val MEDIUM = "medium"
    const val HARD = "hard"

    fun label(d: String) = when (d) {
        EASY -> "Лёгкая"
        MEDIUM -> "Средняя"
        HARD -> "Сложная"
        else -> d
    }
}

object TaskKind {
    fun label(k: String) = when (k) {
        "write" -> "Напиши программу"
        "complete" -> "Допиши код"
        "fix" -> "Исправь ошибку"
        "predict" -> "Предскажи результат"
        "practical" -> "Практическая задача"
        else -> k
    }
}
