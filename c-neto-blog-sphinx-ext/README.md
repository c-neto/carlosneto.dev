# c-neto-blog-sphinx-ext

Um blog em Sphinx que funciona com qualquer tema: home com posts em destaque e recentes,
lista com filtros e busca, sidebar do autor, data e histórico do post, sumário, AI TL;DR,
Share, blocos recolhidos (`dropdown`), busca no Ctrl+K, assinatura, "Read next", comentários (Giscus), social cards, animações e emojis (`:nome:`, com os desenhos em `src/cneto_ext/static/emoji/`; ícones do Font Awesome Free, CC BY 4.0).

```python
extensions = ["cneto_ext"]
html_theme = "alabaster"   # ou qualquer outro
```

Posts em `blog/<ano>/<AAAA-MM-DD>-<slug>.md`, e uma página `blog.md` para a lista.

| Opção | Para quê |
| --- | --- |
| `blog_baseurl` | Endereço do site: feed, social cards e links de compartilhar |
| `blog_author_bio`, `blog_author_roles`, `blog_author_links` | Sidebar e assinatura |
| `blog_author_photo`, `blog_author_avatar`, `blog_author_icon` | Foto na sidebar, nos social cards e nos links entre posts |
| `blog_repository`, `blog_giscus` | Link do histórico e comentários |
| `blog_featured` | Lista de `(documento, svg)` dos destaques da home |
| `blog_utc_offset` | Fuso que decide se um post de data futura já pode sair |

Variáveis de ambiente: `SPHINX_FUTURE_POSTS=1` mostra os agendados, `SPHINX_DRAFTS=1` os rascunhos.
