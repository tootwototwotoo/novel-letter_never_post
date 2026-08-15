# 《未寄出的信》

> 有些信，她这一生都没能寄出。

高二那年春天，班里转来了一个男生。他在天台递给她一颗糖，下雨时把伞往她那边倾了半边。他借给她一本旧诗集，书页边角有一串数字，和两句诗——今宵花影重，心字为谁封。

从高中到大学，从校服到婚纱，她以为这辈子就是他了。领证前一天，他留下一句话："我们……不能领证了。"然后消失。

一年后，他成了她的顶头上司，像什么都没发生过。她把那本旧诗集翻了一遍又一遍，忽然发现——书页边角的数字，好像一直在等一个人来解开。

- 全文共 40 章
- 在线阅读：[https://tootwototwotoo.github.io/novel-letter_never_post/](https://tootwototwotoo.github.io/novel-letter_never_post/)

## 本地运行

```bash
# 直接双击 index.html，或用任意静态服务器
python -m http.server 8000
# 打开 http://localhost:8000
```

## 重新生成网页（更新章节后）

```bash
python tools/build_site.py
```

生成脚本会读取小说源目录 `../正文/` 下的 `第NN章_*.md`，重新生成 `index.html` 与 `chapters/` 下的各章页面。
