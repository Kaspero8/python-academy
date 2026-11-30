package com.pythonacademy.app.domain

import com.pythonacademy.app.data.content.Course

/** Результат поиска по курсу: урок, конспект или задача. */
data class SearchHit(
    val kind: Kind,
    val lessonId: String,
    val taskId: String? = null,
    val title: String,
    val subtitle: String,
    val snippet: String,
    val score: Int,
) {
    enum class Kind { LESSON, NOTE, TASK }
}

/** Полнотекстовый поиск без учёта регистра по урокам, конспектам и задачам (офлайн). */
object CourseSearch {
    private val markup = Regex("[*`#>!]")

    fun search(course: Course, rawQuery: String, limit: Int = 60): List<SearchHit> {
        val query = rawQuery.trim()
        if (query.length < 2) return emptyList()
        val words = query.lowercase().split(Regex("\\s+")).filter { it.isNotEmpty() }
        val hits = mutableListOf<SearchHit>()
        for (level in course.levels) for (lesson in level.lessons) {
            val where = "Уровень ${level.id} · ${lesson.title}"
            val theory = lesson.theory + "\n" + lesson.examples.joinToString("\n") { it.title + "\n" + it.code }
            score(lesson.title, lesson.summary + "\n" + theory, words)?.let { (sc, sn) ->
                hits += SearchHit(SearchHit.Kind.LESSON, lesson.id, null, lesson.title, "Урок · уровень ${level.id}", sn, sc + 5)
            }
            val n = lesson.note
            val noteText = listOf(n.definition, n.rules.joinToString("\n"), n.syntax, n.code, n.remarks.joinToString("\n")).joinToString("\n")
            score(n.title, noteText, words)?.let { (sc, sn) ->
                hits += SearchHit(SearchHit.Kind.NOTE, lesson.id, null, "Конспект: ${n.title}", where, sn, sc + 3)
            }
            for (t in lesson.tasks) {
                score(t.title, t.prompt, words)?.let { (sc, sn) ->
                    hits += SearchHit(SearchHit.Kind.TASK, lesson.id, t.id, t.title, "Задача · $where", sn, sc)
                }
            }
        }
        return hits.sortedByDescending { it.score }.take(limit)
    }

    /** null — не все слова найдены. Совпадение в заголовке весит больше. */
    private fun score(title: String, body: String, words: List<String>): Pair<Int, String>? {
        val t = title.lowercase()
        val b = body.lowercase()
        var sc = 0
        for (w in words) {
            val inTitle = t.contains(w)
            val inBody = b.contains(w)
            if (!inTitle && !inBody) return null
            if (inTitle) sc += 10
            if (inBody) sc += 1
        }
        return sc to snippet(body, words.first())
    }

    fun snippet(body: String, word: String, radius: Int = 60): String {
        val i = body.lowercase().indexOf(word)
        if (i < 0) return body.take(radius * 2).replace(markup, "").replace('\n', ' ').trim()
        val from = (i - radius).coerceAtLeast(0)
        val to = (i + word.length + radius).coerceAtMost(body.length)
        val core = body.substring(from, to).replace(markup, "").replace(Regex("\\s+"), " ").trim()
        return (if (from > 0) "…" else "") + core + (if (to < body.length) "…" else "")
    }
}
