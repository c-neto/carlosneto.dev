# Conteúdo e identidade do blog. Os recursos vêm de cneto_ext
# (c-neto-blog-sphinx-ext/); a aparência, do html_theme, que pode ser qualquer um.
project = "Carlos Neto"
author = "Carlos Neto"
copyright = "2023, Carlos Neto"

extensions = ["cneto_ext"]
html_theme = "cneto"
# O código dos pacotes não é conteúdo do site.
exclude_patterns = ["c-neto-blog-sphinx-ext", "c-neto-blog-sphinx-theme"]

html_logo = "_static/profile-color-circle-small.png"
html_favicon = "_static/profile-color-circle-small.png"
html_title = "Carlos Neto's Blog"
html_static_path = ["_static"]
html_extra_path = ["feed.xml"]
html_css_files = ["featured/featured.css"]

blog_baseurl = "https://carlosneto.dev"
blog_feed_subtitle = "DevOps, Kubernetes, AWS, OpenSearch, and Python"
blog_utc_offset = -3  # Brasília: um post só entra no ar no seu dia

blog_repository = "c-neto/carlosneto.dev"
blog_giscus = {"repo_id": "R_kgDOKgwGNA", "category": "General", "category_id": "DIC_kwDOKgwGNM4CaKBI"}

blog_author_photo = "_static/profile-bw.png"
blog_author_avatar = "_static/profile-color-circle.png"
blog_author_icon = "_static/profile-color-circle-small.png"
blog_author_roles = ["CNCF Kubestronaut", "15x CNCF", "AWS Solutions Architect"]
blog_author_bio = (
    "DevOps Engineer with 8+ years of experience, specializing in Kubernetes, AWS, OpenSearch, "
    "Python, and Tech Writing.\nHolds 20+ certifications, including CNCF Kubestronaut, and contributes "
    "to the official documentation of OpenSearch, Fluent Bit, and External Secrets Operator."
)
blog_author_links = [
    ("LinkedIn", "https://www.linkedin.com/in/c-neto/"),
    ("Resume/CV", "https://raw.githubusercontent.com/c-neto/c-neto/refs/heads/main/carlos-neto-cv-latex.pdf"),
    ("Certifications", "https://www.credly.com/users/c-neto/badges"),
    ("GitHub", "https://github.com/c-neto"),
]

# "Most relevant posts" da home: o post e o desenho dele, nesta ordem.
blog_featured = [
    ("blog/2026/2026-11-15-kubestronaut-journey", "_static/featured/kubestronaut.svg"),
    ("blog/2026/2026-07-15-vim-kubernetes-exams", "_static/featured/vim.svg"),
    ("blog/2024/2024-02-08-starship-zsh", "_static/featured/zsh.svg"),
    ("blog/2026/2026-11-08-opensearch-hot-instance-store", "_static/featured/opensearch.svg"),
    ("blog/2026/2026-11-11-opensearch-alias-filtered-by-field", "_static/featured/alias.svg"),
    ("blog/2026/2026-12-10-cilium-packet-flow", "_static/featured/cilium.svg"),
]
