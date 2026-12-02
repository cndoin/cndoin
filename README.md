<img src="https://raw.githubusercontent.com/cndoin/cndoin/main/card.svg" alt="lindz — cndoin" width="900">

---

### cndoin

**lindz** · china · 从 2023 年就在这里

做 AI agent 工具。最近在写 DeepSeek Harness 的插件工具链。

---

#### 在做的

**[dsh-service-check](https://github.com/cndoin/dsh-service-check)** — 装 DSH 插件之前先查一遍

有一类插件错误装的时候不报：插件声明了 `export const inject = ['tools']`，然后调用 `ctx.tools.registr()`。DSH 装得下，Host 起得来，patch 也应用了，直到那行执行才抛。方法名是 Host 在运行时才解析的字符串，linter 看不出来。

这个工具把每个 `ctx.<service>.<method>()` 拿一份从运行中的 Harness 抓下来的 109 个 Host Service 目录去比对。

```sh
npx github:cndoin/dsh-service-check doctor ../my-plugin
```

零依赖，Node 20+，无需构建，253 个测试，46 条规则。

**边界**：只做静态检查，不执行被检查的代码。读不出结构的写法（工厂函数、展开、定义在别处）直接跳过而不是猜 —— 宁可漏报也不误报。

---

#### 一点说明

这个主页的上半部分是手写 SVG，动效由 SMIL 驱动，不跑任何脚本。

如果它在你浏览器里是静止的，那是渲染环境的问题，不是文件坏了 —— 静态版本身是完整的。
