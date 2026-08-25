# Classy Projects

Static marketing site for Classy Projects. Digital marketing, AI, software and strategy.

23 hand written HTML pages, no build step and no dependencies. Fonts come from Google
Fonts, everything else is inline. Light theme is the default, dark is a toggle and the
choice is remembered in localStorage.

## Structure

    index.html            Home
    services.html         Services index
    advertising.html      Service pages
    ai.html
    software.html
    growth.html
    work.html             Work index
    work-*.html           Five case pages
    blog.html             Blog index
    blog-*.html           Eight articles
    about.html
    contact.html
    assistant-demo.js     Scripted preview of the assistant widget, openly labelled
    netlify.toml          Publishes the repository root as is
    sitemap.xml
    robots.txt

## Local preview

    python3 -m http.server 8913

Then open http://localhost:8913/index.html

## Deployment

Netlify, connected to this repository. There is no build command. The publish
directory is the repository root.
