// Логика прогресса (перенос юнит-тестов Android-версии): серия, заморозки, XP без повторов.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import * as esbuild from 'esbuild';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(root, 'test', '.domain.mjs');
await esbuild.build({ entryPoints: [path.join(root, 'src', 'renderer', 'domain.js')], outfile: out, format: 'esm', bundle: true, logLevel: 'error' });
const d = await import(pathToFileURL(out).href);
fs.rmSync(out);

const index = JSON.parse(fs.readFileSync(path.join(root, 'gen', 'course', 'index.json'), 'utf8'));
const course = d.indexCourse({ version: index.version, levels: index.levels.map((l) => JSON.parse(fs.readFileSync(path.join(root, 'gen', 'course', l.file), 'utf8'))) });

test('структура курса: 6 уровней, 163 урока, 922 задачи', () => {
  assert.equal(course.levels.length, 6);
  assert.equal(course.lessons.length, 163);
  assert.equal(course.totalTasks, 922);
});

test('серия считается по дням подряд и прерывается после пропуска', () => {
  const t = 1000;
  assert.equal(d.computeStreak([t - 2, t - 1, t], [], t).current, 3);
  assert.equal(d.computeStreak([t - 2, t - 1], [], t).status, 'risk');
  assert.equal(d.computeStreak([t - 3, t - 2], [], t).status, 'broken');
  assert.equal(d.computeStreak([t - 3, t - 2], [], t).longest, 2);
  assert.equal(d.computeStreak([t - 3, t - 1], [t - 2], t).current, 2);
});

test('заморозка закрывает пропуск, только если её хватает на весь пропуск', () => {
  const t = 1000;
  assert.deepEqual(d.daysToFreeze([t - 2], [], t, 1), [t - 1]);
  assert.deepEqual(d.daysToFreeze([t - 3], [], t, 1), []);
  assert.deepEqual(d.daysToFreeze([t - 1], [], t, 1), []);
});

test('XP за задачу начисляется один раз, серия начинается', () => {
  const D = d.emptyData();
  const task = course.lessons[0].tasks[0];
  const r1 = d.recordAttempt(course, D, task.id, task.solution, true);
  const r2 = d.recordAttempt(course, D, task.id, task.solution, true);
  assert.equal(r1.xp, d.Xp.task(task.difficulty));
  assert.equal(r2.xp, 0);
  assert.equal(d.summary(course, D).streak.current, 1);
  assert.ok(D.achievements.first_task);
});

test('тест от 60% завершает урок, ошибки попадают в повторение', () => {
  const D = d.emptyData();
  const l = course.lessons[0];
  const res = d.submitQuiz(course, D, l, l.quiz.length - 1, l.quiz.length, [], new Set([0]));
  assert.ok(res.passed);
  assert.ok(D.lessons[l.id].completed);
  assert.equal(d.activeReviewCount(D), 1);
  assert.equal(d.summary(course, D).currentLesson.id, course.lessons[1].id);
});

test('текстовые ответы сравниваются без лишних пробелов и кавычек', () => {
  assert.ok(d.answersMatch('  Мне 20 лет ', 'Мне 20 лет'));
  assert.ok(d.answersMatch("'abc'", 'abc'));
  assert.ok(!d.answersMatch('10', '10.0'));
});

test('задание дня одно и то же в течение дня', () => {
  const D = d.emptyData();
  const a = d.dailyState(course, D);
  const b = d.dailyState(course, D);
  assert.equal(a.task.id, b.task.id);
  assert.equal(a.question, b.question);
});
