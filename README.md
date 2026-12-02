### cndoin

DeepSeek Harness 插件开发工具。

**dsh-service-check** — 装插件之前先查一遍：它注入的 Host Service 和方法是否真的存在。

```sh
npx github:cndoin/dsh-service-check doctor ../my-plugin
```

有一种插件错误装的时候不报：声明了 `export const inject = ['tools']`，然后调用 `ctx.tools.registr()`。DSH 装得下，Host 起得来，patch 也应用了，直到那行执行才抛。方法名是 Host 在运行时才解析的字符串，linter 看不出来。

这个工具把每个 `ctx.<service>.<method>()` 拿一份从运行中的 Harness 抓下来的 **109 个 Host Service 目录**去比对：

```
broken-demo
  ⚠ service/unknown-method  ctx.tools.registr() is not a method the catalog records for "tools"
      Recorded methods: register, restrict, get, executable, async resolve, definitions, schemas, …
```

- `new` 生成一个已经符合规则的包（44 条规则：清单、patch、插件行、客户端半边、显示元数据、Service 使用）
- `doctor --remote <url>` 不用克隆就能查一个仓库
- 零依赖，Node 20+，无需构建，242 个测试

**已知边界**：只做静态检查，不执行被检查的代码；读不出结构的写法（工厂函数、展开、定义在别处）直接跳过而不是猜 —— **宁可漏报也不误报**。用 64 个真实社区插件验证过，目前 0 误报。

→ [cndoin/dsh-service-check](https://github.com/cndoin/dsh-service-check) · MIT

---

**dsh-service-check** — validate a DSH plugin's injected Host Services and method calls before installing it.

One class of plugin bug does not fail at install: a plugin declares `export const inject = ['tools']`, then calls a method the Service does not have. DSH loads it, the Host starts, the patch applies, and nothing complains until that line runs. The method name is a string the Host resolves at runtime, so a linter cannot see it.

It compares every `ctx.<service>.<method>()` against a catalog of **109 Host Services captured from a running Harness**.

`new` scaffolds a compliant bundle; `doctor` checks one; `doctor --remote <url>` checks a repository without cloning it. Zero dependencies, Node 20+, nothing to build, 242 tests.

**Limits**: static inspection only — the checked code is never executed. A shape it cannot read (a factory, a spread, a definition in another file) is skipped rather than guessed, so it errs toward silence. Run against 64 real community plugins with no false positives so far.
