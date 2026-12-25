---
title: Multilingual Documentation
lang: en
locale: en-US
language_name: English
translation_key: bmforge-multilingual-documentation
---

**This page governs static Jekyll documentation, not application runtime localization.** For all new application's interface and CLI messages, see [Application Localization]({{ site.baseurl }}{% link pages/component-localization.md %}), which prepares stable keys and an English source catalogue from the first release.

Translate documentation only after the project is complete, when its interface and content have settled. During development, prepare the English metadata and configuration using [Jekyll Setup]({{ site.baseurl }}{% link pages/jekyll-setup.md %}). This avoids maintaining translations while the project is still evolving.

## Organize the Translations

With `multilingual.enabled: true`, bmtheme links the available versions of
the current page. Readers choose a language explicitly. Each translation
has its own URL. The theme does not redirect based on browser settings.
Maintain the Markdown files in the project and let the theme build the links.

Follow the blog's directory convention: English at the root and translated content under a language directory. For Simplified Chinese, use `zh-CN/index.md` for the translated homepage and `zh-CN/pages/` for translated guides. Reuse images from `pages/images/` unless an image itself needs translation. Add other languages using their own language directories.

## Pair the Pages

For every page, including the homepage:

- Set `lang` to the content language, such as `en` or `zh-CN`.
- Set `locale` for the page metadata, such as `en-US` or `zh-CN`.
- Set `language_name` to the label shown in the selector, such as `English` or `简体中文`.
- Give all translations of that page the same stable `translation_key`. Use a different key for each distinct page and only one file per language for each key.
- Give each translation a distinct URL. Keep the English URL stable and prefix translated URLs with the language code.

For example, an English guide at `pages/guide.md` starts with:

```yaml
---
title: "Project Guide"
lang: en
locale: en-US
language_name: English
translation_key: __PROJECT_SLUG__-guide
permalink: /pages/guide/
---
```

Its Simplified Chinese counterpart at `zh-CN/pages/guide.md` starts with:

```yaml
---
title: "项目指南"
lang: zh-CN
locale: zh-CN
language_name: 简体中文
translation_key: __PROJECT_SLUG__-guide
permalink: /zh-CN/pages/guide/
---
```

## Translate the Homepage and Navigation

For `zh-CN/index.md`, use the English homepage's `translation_key`, Chinese language metadata, `layout: single`, and `permalink: /zh-CN/`. Translate the overview and navigation. Use `layout: single` for documentation homepages; the blog's custom translated post listing is specific to its blog layout.

{% raw %}
Translated guides should link back to their language's homepage, for
example `[文档首页]({{ '/zh-CN/' | relative_url }})`. Link to translated
guides where available. Label English-only destinations. Preserve code,
commands, configuration keys and shared asset paths.
{% endraw %}

Set `author.translations.<lang>.home` to each translated homepage path,
such as `/zh-CN/`, so the masthead and footer return there. The same
profile can supply localized `name`, `bio`, `location` and `links`.
Missing values use the default author profile.

## Maintain Published Translations

Once translations are published, keep them current with subsequent source changes. Include the English version of every translated page as the default edition. The selector lists only the translations present for the current page; there is no separate language registry to maintain.

## Verify the Translations

- Check each page's language metadata, unique `(translation_key, lang)` pair, and distinct URL.
- Verify that every translated page has an English counterpart and is reachable from its language's index.
- After publication, follow the language links in both directions. Check
  the current language, localized profile and home links. A page with only
  one edition should have no language selector.

---

[Back]({{ site.baseurl }}{% link index.md %})
