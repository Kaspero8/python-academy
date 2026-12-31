package com.pythonacademy.app.data.cloud

import kotlinx.serialization.Serializable
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json

/**
 * Общий документ прогресса: лежит в скрытой папке приложения на Google Диске,
 * один на все устройства. Ключи словарей дней и программ — числа, записанные строкой.
 */
@Serializable
data class ProgressDoc(
    val format: String = FORMAT,
    val v: Int = VERSION,
    /** Когда человек сбросил прогресс (мс); всё более раннее с других устройств не возвращается. */
    val resetAt: Long = 0,
    val name: String = "",
    val freezes: Int = 1,
    val lessons: Map<String, Lesson> = emptyMap(),
    val tasks: Map<String, Task> = emptyMap(),
    val notes: Map<String, Note> = emptyMap(),
    val events: Map<String, Event> = emptyMap(),
    /** Ключ — "<урок>|<время сдачи>". */
    val quizzes: Map<String, Quiz> = emptyMap(),
    val achievements: Map<String, Long> = emptyMap(),
    val reviews: Map<String, Review> = emptyMap(),
    val daily: Map<Long, Daily> = emptyMap(),
    val days: Map<Long, Day> = emptyMap(),
    /** Ключ — время создания программы: номера в базах устройств разные. */
    val programs: Map<Long, Program> = emptyMap(),
    /** Удалённые программы: ключ и время последнего изменения удалённого варианта. */
    val deletedPrograms: Map<Long, Long> = emptyMap(),
) {
    @Serializable
    data class Lesson(
        val levelId: Int, val theoryRead: Boolean, val completed: Boolean, val completedAt: Long?,
        val bestQuizPercent: Int, val lastOpenedAt: Long,
    )

    @Serializable
    data class Task(
        val lessonId: String, val attempts: Int, val solved: Boolean, val solvedAt: Long?,
        val lastCode: String, val hintsShown: Int, val solutionShown: Boolean,
    )

    @Serializable
    data class Note(val levelId: Int, val status: Int, val startedAt: Long?, val rewrittenAt: Long?)

    @Serializable
    data class Event(val type: String, val day: Long, val ts: Long, val xp: Int, val streak: Boolean)

    @Serializable
    data class Quiz(val correct: Int, val total: Int, val answers: List<String>)

    @Serializable
    data class Review(
        val kind: String, val lessonId: String, val ref: String, val stage: Int, val dueDay: Long,
        val createdAt: Long, val lastReviewedDay: Long?, val done: Boolean,
    )

    @Serializable
    data class Daily(
        val questionLessonId: String, val questionIndex: Int, val order: List<Int>, val chosen: Int?,
        val correct: Boolean?, val taskId: String, val taskSolved: Boolean,
    )

    @Serializable
    data class Day(
        val lessons: Int = 0, val tasks: Int = 0, val quizzes: Int = 0, val dailyTasks: Int = 0, val notes: Int = 0,
        val xp: Int = 0, val studySeconds: Long = 0, val frozen: Boolean = false,
    )

    @Serializable
    data class Program(val title: String, val code: String, val stdin: String, val updatedAt: Long)

    fun toJson(): String = json.encodeToString(serializer(), this)

    companion object {
        const val FORMAT = "python-academy-sync"
        const val VERSION = 1
        private val json = Json { ignoreUnknownKeys = true; encodeDefaults = true }

        /** Чужой или более новый формат не трогаем, чтобы ничего не испортить. */
        fun parse(text: String): ProgressDoc {
            val doc = try {
                json.decodeFromString(serializer(), text)
            } catch (e: SerializationException) {
                // Новая версия могла поменять сами поля — тогда разбор не удастся, но номер версии виден.
                val newer = Regex("\"v\"\\s*:\\s*(\\d+)").findAll(text).any { it.groupValues[1].toInt() > VERSION }
                error(if (newer) NEWER else BROKEN)
            }
            check(doc.v <= VERSION) { NEWER }
            check(doc.format == FORMAT) { BROKEN }
            return doc
        }

        private const val BROKEN = "Файл прогресса на Google Диске повреждён"
        private const val NEWER = "Прогресс сохранён новой версией приложения. Обновите Python Academy на этом телефоне"
    }
}

/**
 * Трёхстороннее слияние: [merge] получает документ прошлой синхронизации этого устройства (base,
 * null при первой), текущий прогресс и документ с Диска. Пройденное только складывается, а base
 * нужен для значений, которые меняются в обе стороны: по нему видно, кто что-то поменял.
 *
 * Те же правила в версии для компьютера: desktop/src/renderer/sync-merge.js. Общие примеры для
 * обеих реализаций — в tools/sync-fixtures, меняйте правила сразу в двух местах.
 */
object ProgressMerge {
    private const val MAX_FREEZES = 2
    private const val DAILY_KEEP_DAYS = 60
    private const val DAY_SECONDS = 86_400L

    fun merge(base: ProgressDoc?, local: ProgressDoc, remote: ProgressDoc): ProgressDoc {
        val resetAt = maxOf(local.resetAt, remote.resetAt)
        val b = base?.let { dropBeforeReset(it, resetAt) }
        val l = dropBeforeReset(local, resetAt)
        val r = dropBeforeReset(remote, resetAt)

        val events = both(l.events, r.events) { _, x, y -> if (x.ts <= y.ts) x else y }
        val (days, refund) = mergeDays(b, l, r, events)
        val freezes = when {
            l.freezes == r.freezes -> l.freezes
            b != null -> r.freezes + l.freezes - b.freezes
            else -> maxOf(l.freezes, r.freezes)
        }
        val daily = both(l.daily, r.daily) { k, x, y ->
            pick(b?.daily?.get(k), x, y) { prefer(x, y, y) { listOf(if (it.chosen != null) 1 else 0, if (it.taskSolved) 1 else 0) } }
        }
        val lastDaily = daily.keys.maxOrNull() ?: 0
        val (programs, deleted) = mergePrograms(b, l, r)
        return ProgressDoc(
            resetAt = resetAt,
            name = pick(b?.name, l.name, r.name) { l.name.ifEmpty { r.name } },
            freezes = (freezes + refund).coerceIn(0, MAX_FREEZES),
            lessons = both(l.lessons, r.lessons) { _, x, y -> mergeLesson(x, y) },
            tasks = both(l.tasks, r.tasks) { k, x, y -> mergeTask(b?.tasks?.get(k), x, y) },
            notes = both(l.notes, r.notes) { k, x, y ->
                pick(b?.notes?.get(k), x, y) { prefer(x, y) { listOf(it.status, it.rewrittenAt ?: 0, it.startedAt ?: 0) } }
            },
            events = events,
            quizzes = both(l.quizzes, r.quizzes) { _, x, _ -> x },
            achievements = both(l.achievements, r.achievements) { _, x, y -> minOf(x, y) },
            reviews = both(l.reviews, r.reviews) { k, x, y ->
                pick(b?.reviews?.get(k), x, y) {
                    prefer(x, y) { listOf(it.lastReviewedDay ?: -1, it.createdAt, if (it.done) 0 else 1, -it.stage, -it.dueDay) }
                }
            },
            daily = daily.filterKeys { it >= lastDaily - DAILY_KEEP_DAYS },
            days = days,
            programs = programs,
            deletedPrograms = deleted,
        )
    }

    /** Меняло только одно устройство — берём его вариант; меняли оба — решает [resolve]. */
    private inline fun <T> pick(base: T?, local: T, remote: T, resolve: () -> T): T = when {
        local == remote -> local
        base != null && local == base -> remote
        base != null && remote == base -> local
        else -> resolve()
    }

    /** Сравнивает по списку чисел: у кого раньше больше — тот и выбран, при равенстве — [tie]. */
    private fun <T> prefer(a: T, b: T, tie: T = a, rank: (T) -> List<Number>): T {
        for ((x, y) in rank(a).zip(rank(b))) if (x.toLong() != y.toLong()) return if (x.toLong() > y.toLong()) a else b
        return tie
    }

    private fun minTime(a: Long?, b: Long?): Long? = listOfNotNull(a, b).minOrNull()

    /** Объединяет словари; [join] вызывается только для ключей, которые есть в обоих. */
    private inline fun <K, V : Any> both(l: Map<K, V>, r: Map<K, V>, join: (K, V, V) -> V): Map<K, V> =
        (l.keys + r.keys).associateWith { k ->
            val x = l[k]
            val y = r[k]
            if (x != null && y != null) join(k, x, y) else x ?: y!!
        }

    private fun mergeLesson(l: ProgressDoc.Lesson, r: ProgressDoc.Lesson) = l.copy(
        theoryRead = l.theoryRead || r.theoryRead,
        completed = l.completed || r.completed,
        completedAt = minTime(l.completedAt, r.completedAt),
        bestQuizPercent = maxOf(l.bestQuizPercent, r.bestQuizPercent),
        lastOpenedAt = maxOf(l.lastOpenedAt, r.lastOpenedAt),
    )

    private fun mergeTask(b: ProgressDoc.Task?, l: ProgressDoc.Task, r: ProgressDoc.Task) = l.copy(
        attempts = maxOf(l.attempts, r.attempts),
        solved = l.solved || r.solved,
        solvedAt = minTime(l.solvedAt, r.solvedAt),
        // Два разных черновика: важнее тот, где задача решена, затем где больше попыток, затем длиннее.
        lastCode = pick(b?.lastCode, l.lastCode, r.lastCode) {
            prefer(l, r) { listOf(if (it.solved) 1 else 0, it.attempts, it.lastCode.length) }.lastCode
        },
        hintsShown = maxOf(l.hintsShown, r.hintsShown),
        solutionShown = l.solutionShown || r.solutionShown,
    )

    /** После «Сбросить прогресс» старый прогресс других устройств не возвращается. Программы остаются. */
    private fun dropBeforeReset(doc: ProgressDoc, resetAt: Long): ProgressDoc =
        if (doc.resetAt >= resetAt) doc
        else ProgressDoc(resetAt = resetAt, name = doc.name, programs = doc.programs, deletedPrograms = doc.deletedPrograms)

    private fun mergePrograms(b: ProgressDoc?, l: ProgressDoc, r: ProgressDoc): Pair<Map<Long, ProgressDoc.Program>, Map<Long, Long>> {
        // Программа, которая была при прошлой синхронизации и исчезла, — удалена на этом устройстве.
        val removed = b?.programs.orEmpty().filterKeys { it !in l.programs }.mapValues { it.value.updatedAt }
        val deleted = both(both(l.deletedPrograms, r.deletedPrograms) { _, x, y -> maxOf(x, y) }, removed) { _, x, y -> maxOf(x, y) }
        val copies = mutableMapOf<Long, ProgressDoc.Program>()
        val programs = both(l.programs, r.programs) { k, x, y ->
            val old = b?.programs?.get(k)
            pick(old, x, y) {
                val win = prefer(x, y) { listOf(it.updatedAt) }
                val lose = if (win === x) y else x
                // Программу изменили на двух устройствах: проигравший вариант сохраняем копией.
                if (old != null && lose.code != win.code) copies[k + 1] = lose.copy(title = "${lose.title} (другое устройство)")
                win
            }
        }
        // Изменённая после удаления программа остаётся.
        return (copies + programs).filter { (k, p) -> deleted[k].let { it == null || p.updatedAt > it } } to deleted
    }

    private fun mergeDays(b: ProgressDoc?, l: ProgressDoc, r: ProgressDoc, events: Map<String, ProgressDoc.Event>): Pair<Map<Long, ProgressDoc.Day>, Int> {
        val none = ProgressDoc.Day()
        val byDay = events.values.groupBy { it.day }
        var refund = 0
        val days = (l.days.keys + r.days.keys + byDay.keys).associateWith { k ->
            val x = l.days[k] ?: none
            val y = r.days[k] ?: none
            val z = b?.days?.get(k) ?: none
            val ev = byDay[k].orEmpty()
            // Не меньше, чем было на любом устройстве: активный день не должен стать пропущенным.
            fun most(a: Int, c: Int, type: String) = maxOf(a, c, ev.count { it.type == type })
            val seconds = when {
                x.studySeconds == y.studySeconds -> x.studySeconds
                b != null -> y.studySeconds + x.studySeconds - z.studySeconds
                else -> maxOf(x.studySeconds, y.studySeconds)
            }
            val day = ProgressDoc.Day(
                lessons = most(x.lessons, y.lessons, "lesson"),
                tasks = most(x.tasks, y.tasks, "task"),
                quizzes = most(x.quizzes, y.quizzes, "quiz"),
                dailyTasks = most(x.dailyTasks, y.dailyTasks, "daily_task"),
                notes = most(x.notes, y.notes, "note"),
                xp = maxOf(x.xp, y.xp, ev.sumOf { it.xp }),
                studySeconds = seconds.coerceIn(0, DAY_SECONDS),
                frozen = if (b != null) pick(z.frozen, x.frozen, y.frozen) { true } else x.frozen || y.frozen,
            )
            if (day.frozen && day.lessons + day.tasks + day.quizzes + day.dailyTasks > 0) {
                // Заморозку потратили на день, когда человек занимался на другом устройстве, — возвращаем.
                refund++
                day.copy(frozen = false)
            } else {
                day
            }
        }
        return days to refund
    }
}
