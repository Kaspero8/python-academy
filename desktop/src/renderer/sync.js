// Синхронизация прогресса: когда запускать и в каком порядке скачивать, объединять и сохранять.
import { merge, toDoc, applyDoc, parseDoc, same } from './sync-merge.js';

/**
 * Одна синхронизация. host — функции главного процесса, getData — текущие данные,
 * changed вызывается после записи объединённого прогресса в данные.
 */
export async function runSync(host, getData, changed) {
  for (let attempt = 0; attempt < 4; attempt++) {
    const { files, texts } = await host.pull();
    const docs = texts.map(parseDoc);
    const remote = docs.length ? docs.slice(1).reduce((a, d) => merge(null, d, a), docs[0]) : null;
    const base = await host.loadBase(getData().syncRev || null);
    const local = toDoc(getData());
    const merged = remote ? merge(base, local, remote) : local;
    if (docs.length !== 1 || !same(merged, docs[0])) {
      if (!(await host.push(JSON.stringify(merged), files))) continue;
    }
    // Пока файл сохранялся, человек мог решить ещё задачу: накладываем результат поверх текущих данных.
    const D = getData();
    applyDoc(D, merge(local, toDoc(D), merged));
    D.syncRev = `${Date.now()}-${Math.random().toString(36).slice(2)}`;
    await changed();
    await host.saveBase(D.syncRev, merged);
    return;
  }
  throw new Error('Прогресс сейчас сохраняет другое устройство. Попробуйте через минуту');
}
