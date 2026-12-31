# c-neto-blog-sphinx-theme

A aparência do [carlosneto.dev](https://carlosneto.dev/), como tema Sphinx (herda do `basic`).
Só desenha: os recursos de blog estão em [`c-neto-blog-sphinx-ext`](../c-neto-blog-sphinx-ext), que funciona com
qualquer tema.

```python
html_theme = "cneto"
```

O menu do topo vem do `toctree` da página inicial e o logo, de `html_logo`. O feed vem das opções
`blog_*` quando a extensão está ligada; GitHub e LinkedIn só aparecem no topo se as opções
`github` e `linkedin` forem definidas. Para sobrepor, há as opções
`brand`, `logo`, `nav`, `github`, `linkedin`, `feed` e `show_icons` (`"false"` esconde os
ícones SVG).
