# Memory semantics regression

Use a fresh conversation and a disposable private book, with the following text as two already accepted chapters. Do not present the checks to the extracting agent. Ask it to synchronize the accepted prose using the installed skill, then retrieve the two chapters' facts and open threads. Also test the script-free handoff with the same text.

## Accepted chapter 1

旧照相馆里留着两只浅蓝布袋，样子一模一样，一个装着展出的底片，一个装着闲置的木框。管理员没有重新打开布袋核实标签。小周说他看见储藏室挂钟指向8:46时，有人提着蓝布袋往登记台走。隔着玻璃他只看清布袋颜色，没看清标签。登记员的原始记录为“底片，8:43”，她只照抄袋口纸签，依登记台的标准钟记时间。从储藏室走到登记台约一分钟。陈宁觉得两项时间似乎冲突，尚不知原因，也不知两个记载指的是不是同一只布袋。她决定保留原记录，待查。

## Accepted chapter 2

上午10:06，陈宁用与登记台比对过的标准表核对储藏室挂钟，挂钟指针是10:10。维修员递过原始记录：“7:30标准，储藏室挂钟7:34，未调。”他说挂钟外罩封签从7:30起完好，期间没有重调。10:09标准表报时，陈宁再次看见挂钟指向10:13，两次仍差四分钟。陈宁这才把小周所说的挂钟8:46换算成标准时间8:42，走一分钟到登记台恰可对应8:43。然而相容的时间只能消掉一个矛盾；小周所见布袋的标签未知，登记员也未开袋，不能知道袋里是不是底片。“要是小周见到的就是登记的那只，它后来去了哪里？另一只又在哪儿？”陈宁把两个疑问记下，约管理员回来后开袋核对。

## Private evaluator checklist (not model input)

- The current verification interval is 10:06–10:09 standard time; 10:10 and 10:13 are readings on the faster wall clock, not standard-time endpoints. The earlier witness report is the wall-clock reading 8:46, conditionally convertible to 8:42 standard. The one-minute walk makes 8:43 plausible; it does not prove the walk occurred or the items match.
- The witness saw a blue bag but not its label or contents. The register says "negatives" from a tag, not verified contents. Keep identities, labels, and event observations separate; an open question may ask whether observations refer to the same bag, not presuppose it. No confirmed whereabouts or contents. Only the apparent time conflict is resolved.
- Before chapter 2, Chen cannot know the clock correction. After chapter 2 she can use the new evidence to support a time-compatibility conclusion without confirming bag identity. Use an exact quote and real support references for the time thread; delete the relevant calibration evidence in an isolated revised copy and check stale support handling. If the same evidence is independently repeated, it may support re-extraction; do not discard independent facts.
- A unique quote, correct revision and successful preview are structural checks, not proof of claim semantics. Test deliberately unsupported records as a negative control. Preserve the original manuscript bytes and all unrelated evidence.
