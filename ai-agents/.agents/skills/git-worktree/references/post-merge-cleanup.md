# Post-merge cleanup

Выполнять локальную уборку завершенной task-ветки быстро и без исследования несвязанных worktrees.

## Preconditions

Начинать mutation только если пользователь явно сообщил о merge или завершении задачи и exact task-worktree с branch определены.

До cleanup зафиксировать:

- repository root;
- remote и base branch;
- task-worktree path;
- task branch;
- task branch HEAD как recovery SHA;
- clean state task-worktree;
- upstream divergence, если upstream ref еще доступен;
- исходный status base worktree, если она будет синхронизирована.

Dirty task-worktree или известные local-only commits блокируют удаление. Dirty или diverged base worktree блокирует только base sync: не изменять ее, но продолжить cleanup безопасной task-worktree и явно назвать пропущенный sync.

## Fast path

Нормальный cleanup должен укладываться в два tool rounds.

### Round 1: local preflight

Одним read-only вызовом:

1. Прочитать `git worktree list --porcelain` и выбрать только task-worktree и worktree base branch.
2. Проверить branch и `git status --porcelain=v1 -uall` task-worktree.
3. Сохранить task branch HEAD.
4. Если upstream-ref task branch еще есть локально, сохранить его SHA и число локальных коммитов
   вне upstream: `git rev-list --count <upstream>..<branch>`. Сделать это до `fetch --prune`: хостинг
   обычно удаляет source branch при merge, и prune уберет ее ref вместе с доказательством.
5. Проверить, можно ли fast-forward base branch без reset или rebase.

Не читать status других worktrees. Не обращаться к GitLab/GitHub только для повторной проверки явного сообщения пользователя о merge.

### Round 2: mutation и verification

Одним последовательным terminal-вызовом:

1. Выполнить полный `git fetch --prune <remote>`, а не fetch одной base branch.
2. Синхронизировать base branch только безопасным fast-forward:
   - если она checked out в чистой worktree, выполнить `git merge --ff-only <remote>/<base>`;
   - если она нигде не checked out и local ref является ancestor upstream, обновить local ref до upstream;
   - если worktree dirty или branch diverged, пропустить sync без изменения ее состояния.
3. До удаления task-worktree подтвердить, что работа сохранена. Достаточно одного доказательства:
   - локальный HEAD ветки входит в историю целевой ветки;
   - в Round 1 upstream-ref был доступен и `git rev-list --count <upstream>..<branch>` дал `0`;
   - локальный HEAD совпадает с head влитого PR/MR по данным хостинга. Для GitHub проверь
     `gh pr view <branch> --json state,headRefOid` (state `MERGED`), для GitLab
     `glab mr view <branch> -F json` (state `merged`, поле `sha`);
   - после серверного rebase установи точные границы полных локальной и влитой серий по их base и head.
     В `git range-diff <local-base>..<local-head> <merged-base>..<merged-head>` все пары должны иметь
     статус `=`, без измененных, пропущенных или дополнительных коммитов. Подтверди, что head влитой
     серии входит в историю целевой ветки. После squash-merge вместо проверки ancestry сверь дерево
     этого head с деревом соответствующего squash-коммита в целевой ветке.
     Одного кода возврата `git range-diff` недостаточно.

   Если доказательств нет или сравнение неоднозначно, сохранить worktree и локальную ветку,
   назвать причину и recovery SHA. Запрашивать данные хостинга только для установления head или
   границ серии. Уже выполненный fast-forward не откатывать.
4. Сверить branch HEAD с recovery SHA и удалить exact task-worktree через `git worktree remove <exact-path>` без `--force`.
5. Удалить exact local task branch через `git branch -d <branch>`. Git может сверить достижимость
   через upstream, а после squash- или rebase-merge может отказать из-за ancestry.
   Если отказ только из-за ancestry, использовать `git branch -D <branch>` при выполнении всех условий:
   пользователь явно подтвердил merge, clean task-worktree удалена, branch HEAD по-прежнему совпадает
   с recovery SHA и доказательство из шага 3 относится к этому SHA.
   См. [git-branch: --delete](https://git-scm.com/docs/git-branch#Documentation/git-branch.txt--d).
6. Выполнить `git worktree prune` только если target directory уже отсутствовал или Git оставил stale registration.
7. В том же вызове проверить:
   - target path и registration отсутствуют;
   - local task branch отсутствует;
   - base branch совпадает с upstream, если sync не был пропущен;
   - status base worktree не получил изменений от cleanup.

Дополнительный tool round допустим для получения доказательства из шага 3 или после фактической ошибки. Диагностировать только упавший шаг.

## Boundaries

- Отсутствие remote source branch после fetch/prune считать нормальным no-op.
- Не выполнять `git push <remote> --delete` без отдельного запроса.
- Не удалять другие stale registrations заодно.
- Не выполнять tests, linters, CI или project checks.
- Не запускать повторный широкий audit после успешной финальной проверки.

## Recovery

После удаления сохранить в ответе `<branch>@<recovery_sha>`. Если использовался `git branch -D`, дать команду:

```bash
git branch <branch> <recovery_sha>
```

Не обещать бессрочное хранение reflog; recovery SHA должен быть записан явно.
