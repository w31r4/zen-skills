# 软件品味参考资料

这些资料整理自原著、设计文档和开源实现。读到一个有意思的设计时，沿着出处去看它解决了什么问题，再回到手里的代码，找出两边的约束有什么不同。

## 按主题查阅

保留原来的 32 个专题编号，方便追溯出处。

| 主题 | 原专题 | 作者与案例 |
|---|---|---|
| [局部代码品味](references/code.md) | 1–3 | Linus Torvalds、Rob Pike、Go |
| [抽象与复杂度](references/abstraction.md) | 4–6、10、25 | Parnas、Ousterhout、Liskov / Guttag、Brooks、Hickey、Spolsky、Evans、Unix |
| [软件演进](references/evolution.md) | 8–9、11、15 | Hyrum’s Law、Fowler、Worse is Better、Wirth |
| [可靠性与容错](references/reliability.md) | 7、12–14、29 | Google SRE、NASA、SQLite、Carmack、Armstrong、Gray |
| [数据建模](references/data-modeling.md) | 16–17 | PROV、GitHub Audit、CloudEvents、Mux、Rails、S3、OneDrive、GitLab、K3s / Kine、Harbor |
| [存储与控制模型](references/data-systems.md) | 26–27、30 | Pet 与 Cattle、Kleppmann、Stonebraker、控制器与工作流 |
| [前端与交互设计](references/frontend.md) | 18–24、28 | Norman、React、Harris、Wathan、Pickering、Frost、Anthony Fu、Russell |
| [Agent 与 DSL](references/agent-dsl.md) | 31–32 | Steele、SICP、Anthropic ACI、Codex、Sutton |

---

## 旧版八个审查问题的思想来源

正文把这些想法归纳为六个方向。这里保留原来的八个视角。挑选和当前设计有关的问题，自己去代码里寻找答案。

1. **Special cases** (Linus): Does this eliminate special cases, or add them?
2. **Hidden decisions** (Parnas/Ousterhout): Does the boundary hide a real design decision, or is it a shallow wrapper?
3. **State inventory** (Hickey/Carmack): What state was introduced? Who owns/mutates/reads/cleans it?
4. **Observable behavior** (Hyrum): What behavior is exposed that callers might accidentally depend on?
5. **Simple vs Easy** (Hickey): Is this simple (few concepts, orthogonal) or merely familiar/convenient?
6. **Unhappy paths & Let it crash** (Armstrong/Gray/Pike): Does transient failure fail fast and expose the fault cleanly, or smear recovery state across layers and tables?
7. **Change locality** (Brooks/Ousterhout): Does this make future changes more local or more global?
8. **Deletability** (SRE/Carmack): Can anything be removed — a parameter, branch, abstraction, layer — without losing correctness?

## 一个问题能带你查到什么？

**四个参数总是一起出现。** 看调用方从哪里获得它们，有没有单独替换其中一个的需求。四个值若共同描述一个概念，把它们放在一起能保证什么约束？

**调用方已经做过一次检查。** 查其他入口是否也保证这个条件，看看两次检查之间状态还能不能改变。漏看一个入口，就可能把保护所有调用方的最后一次检查当成冗余。

**三个地方都认识同一个枚举。** 找到上次增加枚举值的提交。三个地方重复同一个判断，和三个地方分别负责存储、展示、兼容旧格式，改动的文件数可能相同，值得合并的东西却不同。

**如果这张表明天消失了，我们究竟失去了什么？** 找出依赖它的查询，从剩下的数据尝试还原一行。能重算出当前值，也可能永远找不回当时用户确认的那个版本。对照 [Pet 与 Cattle](references/data-systems.md#pet-与-cattle)。

“违反单一职责”“抽个函数”“按最佳实践拆表”都没解释具体困难。把触发问题的调用、使判断发生变化的证据和改法的代价讲清楚，用户才有机会独立检验你的结论。

## 怎样把原则讲到具体代码里

假设一个文件接口返回磁盘上的绝对路径，几个插件取到路径后直接打开文件。现在我们想把文件迁到对象存储。

从 [David Parnas 的信息隐藏原则](https://www.cs.lafayette.edu/~gexia/cs301/resources/parnas.html)看，文件放在哪里是一个很可能变化的决定。接口把路径交了出去，插件也就得知道怎样访问这块磁盘。如果插件只需要文件内容，让它用文件标识打开数据流，存储方式就可以独立变化。

[Hyrum 定律](https://www.hyrumslaw.com/)提醒我们，接口的使用者足够多时，任何能观察到的行为都可能有人依赖。即使文档没承诺永远返回本地路径，那几个直接打开文件的插件也已经依赖了这个行为。假如还有一个插件把路径交给只能读取本地文件的程序，只提供数据流就会让它失效。

我会让新接口隐藏存储位置，同时给确实需要本地文件的调用方提供获取临时副本的方式，讲清副本由谁清理。这是针对这个例子的设计判断。若所有调用方都能消费数据流，临时副本也可以省掉。

## 如何引用相互冲突的设计观点

引用观点时核对原意，指出它解释了眼前哪段代码。例如 Pike 关注数据结构怎样支配程序，Hickey 关注独立的概念怎样纠缠在一起，Ousterhout 关注接口替调用方隐藏了多少复杂性，Torvalds 关注怎样让特殊情况自然消失。Carmack 对空指针的讨论可以帮助我们察觉一个值同时充当标志和地址的风险。

两种观点冲突时，找出它们分别想解决的问题。例如比较“Worse is Better”和“The Right Thing”各自愿意把复杂性留给谁。讨论注释时，对照 Pike 和 Ousterhout 的理由，看看读者缺少的信息能否通过改进代码表达，哪些接口约定仍需要写下来。

## 哪些经验值得留下？

一次有明确证据的失败、反复出现的现象或可靠的一手资料，都可能改变已有判断。复查它适用的范围、能推翻它的反例和已有资料的覆盖情况。项目特有的事实留在项目里。能迁移到其他系统的经验，优先修正相关专题，在获准修改时保留出处并说明改动。
