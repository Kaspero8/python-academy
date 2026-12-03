// Хранение прогресса в одном JSON-файле в папке данных пользователя.
// Запись атомарная (временный файл + rename) и с задержкой, чтобы не писать на диск на каждое нажатие.
'use strict';

const fs = require('node:fs');
const path = require('node:path');

class JsonStore {
  constructor(file) {
    this.file = file;
    this.timer = null;
    this.state = {};
    try {
      this.state = JSON.parse(fs.readFileSync(file, 'utf8'));
    } catch (e) {
      if (fs.existsSync(file)) {
        // Повреждённый файл не перезаписываем молча — сохраняем копию.
        try {
          fs.copyFileSync(file, `${file}.broken-${Date.now()}`);
        } catch {
          /* нет доступа — продолжаем с пустым состоянием */
        }
      }
      this.state = {};
    }
  }

  get() {
    return this.state;
  }

  update(fn) {
    this.state = fn(this.state);
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.flush(), 400);
  }

  flush() {
    clearTimeout(this.timer);
    this.timer = null;
    fs.mkdirSync(path.dirname(this.file), { recursive: true });
    const tmp = `${this.file}.tmp`;
    fs.writeFileSync(tmp, JSON.stringify(this.state), 'utf8');
    fs.renameSync(tmp, this.file);
  }
}

module.exports = { JsonStore };
