/* Skeleton loading between pages: when a link to another page is followed, a
   light outline of a page covers the content area until the next page arrives.
   Shared by the public site and the portal; each sets data-skeleton on <body>
   ("public" or "portal") so the outline matches its layout. */
(function () {
    "use strict";
    var DELAY = 150;          // fast pages never show it
    var GIVE_UP = 10000;      // never leave it stuck (e.g. a file download)
    var timer = null, guard = null, shell = null;

    function build() {
        var el = document.createElement("div");
        el.className = "page-skeleton";
        el.setAttribute("aria-hidden", "true");
        el.innerHTML =
            '<div class="sk-wrap">' +
            '<div class="sk sk-title"></div><div class="sk sk-line"></div><div class="sk sk-line sk-short"></div>' +
            '<div class="sk-grid"><div class="sk sk-card"></div><div class="sk sk-card"></div><div class="sk sk-card"></div></div>' +
            '<div class="sk sk-row"></div><div class="sk sk-row"></div><div class="sk sk-row"></div><div class="sk sk-row"></div>' +
            "</div>";
        document.body.appendChild(el);
        return el;
    }

    function place(el) {
        var top = 0, left = 0;
        var header = document.querySelector(".site-header, .app-topbar");
        if (header && getComputedStyle(header).display !== "none") {
            var r = header.getBoundingClientRect();
            if (r.bottom > 0) { top = r.bottom; }
        }
        var side = document.querySelector(".app-sidebar");
        if (side && getComputedStyle(side).position === "fixed" && side.getBoundingClientRect().left >= 0) {
            left = side.getBoundingClientRect().right;
        }
        el.style.top = top + "px";
        el.style.left = left + "px";
    }

    function show() {
        shell = shell || build();
        place(shell);
        shell.classList.add("is-on");
        document.documentElement.setAttribute("aria-busy", "true");
        guard = setTimeout(hide, GIVE_UP);
    }

    function hide() {
        clearTimeout(timer); clearTimeout(guard);
        timer = guard = null;
        if (shell) { shell.classList.remove("is-on"); }
        document.documentElement.removeAttribute("aria-busy");
    }

    function isPageLink(a, event) {
        if (event.defaultPrevented || event.button !== 0) { return false; }
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) { return false; }
        if (a.hasAttribute("download") || (a.target && a.target !== "_self")) { return false; }
        if (a.getAttribute("href").charAt(0) === "#") { return false; }
        var url;
        try { url = new URL(a.href, location.href); } catch (e) { return false; }
        if (url.origin !== location.origin) { return false; }
        if (url.pathname === location.pathname && url.search === location.search) { return false; }
        if (/\.(csv|xlsx|pdf|zip|png|jpe?g|webp)$/i.test(url.pathname)) { return false; }
        if (/\/(download|backup)(\/|$)/.test(url.pathname)) { return false; }
        return true;
    }

    document.addEventListener("click", function (event) {
        var a = event.target.closest && event.target.closest("a[href]");
        if (!a || !isPageLink(a, event)) { return; }
        clearTimeout(timer);
        timer = setTimeout(show, DELAY);
    });
    // Coming back with the browser's Back button restores the old page: hide it.
    window.addEventListener("pageshow", hide);
    window.addEventListener("pagehide", function () { clearTimeout(timer); });
})();
