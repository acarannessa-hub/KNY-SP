/* Skeleton loading between pages. When a link to another page is followed, an
   outline shaped like THAT page (its header, stats, tables, cards or form)
   covers the content area until the page arrives. Shared by the public site
   and the portal. Layouts are picked from the destination's path below. */
(function () {
    "use strict";
    var DELAY = 150;          // fast pages never show it
    var GIVE_UP = 10000;      // never leave it stuck (e.g. a file download)
    var timer = null, guard = null, shell = null;

    // ---------- building blocks ----------
    function b(cls, style) { return '<div class="sk ' + cls + '"' + (style ? ' style="' + style + '"' : "") + "></div>"; }
    function rep(n, html) { var s = ""; for (var i = 0; i < n; i++) { s += typeof html === "function" ? html(i) : html; } return s; }
    function lines(n) { return rep(n, function (i) { return b("sk-text", "width:" + [92, 84, 88, 70, 80][i % 5] + "%"); }); }

    // portal pieces
    function pHeader(stats) {
        return '<div class="skp-head"><div class="skp-head-text">' + b("sk-h1") + b("sk-text", "width:70%") + b("sk-text", "width:52%") +
            "</div>" + (stats ? '<div class="skp-stats">' + rep(stats, '<div class="skp-stat">' + b("sk-mini") + b("sk-num") + "</div>") + "</div>" : "") + "</div>";
    }
    function pTable(rows, cols, toolbar) {
        return '<div class="skp-card">' + (toolbar ? '<div class="skp-toolbar">' + b("sk-text", "width:30%") + '<div class="skp-btns">' + b("sk-btn") + b("sk-btn sk-btn-primary") + "</div></div>" : "") +
            '<div class="skp-row skp-row-head">' + rep(cols, b("sk-mini")) + "</div>" +
            rep(rows, '<div class="skp-row">' + rep(cols, function (i) { return b("sk-cell", "width:" + [70, 55, 62, 48, 40, 58][i % 6] + "%"); }) + "</div>") + "</div>";
    }
    function pPanel(content) { return '<div class="skp-card skp-pad">' + b("sk-h2") + content + "</div>"; }
    function pForm(fields) { return '<div class="skp-card skp-pad skp-form">' + rep(fields, '<div class="skp-field">' + b("sk-mini") + b("sk-input") + "</div>") + '<div class="skp-btns skp-end">' + b("sk-btn sk-btn-primary") + "</div></div>"; }

    // public pieces
    function uHead(tint) {
        return '<div class="sku-head" style="--tint:' + tint + '"><div class="sku-wrap"><div class="sku-head-text">' +
            b("sk-mini", "width:110px") + b("sk-mark") + b("sku-h1") + b("sk-text", "width:80%") + b("sk-text", "width:58%") + "</div></div></div>" +
            '<div class="sku-tabs"><div class="sku-wrap">' + rep(4, b("sku-tab")) + "</div></div>";
    }
    function uSection(inner) { return '<div class="sku-section"><div class="sku-wrap">' + b("sku-h2") + inner + "</div></div>"; }

    var TINT = {
        introduction: "#efebfa", constitution: "#ebe8f6", "best-practices": "#e3f2f4", roster: "#e6f0e4",
        advocacies: "#ebf4e5", events: "#fbf4d6", "financial-dashboard": "#e2f4f7", contact: "#ecedf1", achievements: "#fbeaf2"
    };

    var LAYOUTS = {
        // ---- public ----
        home: function () {
            return '<div class="sku-hero">' + b("sk-mark sk-center") + b("sku-title sk-center") + b("sku-sub sk-center") + b("sku-sub2 sk-center") +
                '<div class="sku-actions">' + b("sku-pill sku-pill-primary") + b("sku-pill") + '</div><div class="sku-ground"></div></div>';
        },
        "public-text": function (p) { return uHead(TINT[p] || "#efebfa") + uSection('<div class="sku-col">' + lines(4) + "</div>") + uSection('<div class="sku-col">' + lines(3) + "</div>"); },
        "public-list": function (p) { return uHead(TINT[p]) + uSection(rep(3, '<div class="sku-item">' + b("sku-badge") + '<div class="sku-item-text">' + b("sk-h3") + lines(2) + "</div></div>")); },
        "public-book": function (p) { return uHead(TINT[p]) + '<div class="sku-section sku-book-bg"><div class="sku-book">' + b("sku-h2 sk-center") + lines(6) + "</div></div>"; },
        "public-people": function (p) { return uHead(TINT[p]) + uSection('<div class="sku-grid sku-grid-4">' + rep(8, '<div class="sku-person">' + b("sku-avatar") + b("sk-h3 sk-center") + b("sk-text sk-center", "width:60%") + "</div>") + "</div>"); },
        "public-cards": function (p) { return uHead(TINT[p]) + uSection('<div class="sku-grid sku-grid-3">' + rep(6, '<div class="sku-card">' + b("sku-photo") + b("sk-mini", "width:60px") + b("sk-h3") + lines(2) + "</div>") + "</div>"); },
        "public-events": function (p) { return uHead(TINT[p]) + uSection(rep(3, '<div class="sku-event">' + b("sku-date") + '<div class="sku-item-text">' + b("sk-h3") + lines(2) + "</div></div>")); },
        "public-finance": function (p) { return uHead(TINT[p]) + uSection('<div class="sku-kpis">' + rep(4, '<div class="sku-kpi">' + b("sk-mini") + b("sk-num") + "</div>") + '</div><div class="sku-grid sku-grid-2">' + rep(2, b("sku-chart")) + "</div>"); },
        "public-contact": function (p) { return uHead(TINT[p]) + uSection('<div class="sku-grid sku-grid-2"><div>' + rep(4, b("sk-text", "width:70%")) + '</div><div class="sku-card">' + rep(4, b("sk-input")) + b("sku-pill sku-pill-primary") + "</div></div>"); },
        // ---- portal ----
        overview: function () { return pHeader(3) + '<div class="skp-grid"><div>' + pPanel(b("sk-row-soft")) + pPanel(lines(2)) + pPanel('<div class="skp-trio">' + rep(3, '<div>' + b("sk-mini") + b("sk-num") + "</div>") + "</div>") + "</div><div>" + pPanel(rep(2, b("sk-row-soft"))) + pPanel(rep(6, b("sk-text", "width:75%"))) + "</div></div>"; },
        "finance-overview": function () { return pHeader(3) + pTable(5, 4, false) + pTable(5, 4, false); },
        ledger: function () { return '<div class="skp-back">' + b("sk-mini", "width:110px") + "</div>" + pHeader(3) + pTable(6, 5, true); },
        "table-page": function () { return pHeader(3) + pTable(7, 5, true); },
        events: function () { return pHeader(2) + pTable(4, 6, true) + pTable(2, 4, false); },
        dues: function () { return pHeader(2) + '<div class="skp-card skp-filter">' + rep(3, b("sk-btn")) + "</div>" + pTable(5, 4, false) + pPanel(b("sk-area")); },
        "form-page": function () { return pHeader(0) + pForm(3); },
        exports: function () { return pHeader(1) + '<div class="skp-card skp-pad">' + b("sk-h2") + '<div class="skp-options">' + rep(6, b("sk-option")) + "</div>" + rep(2, '<div class="skp-field">' + b("sk-mini") + b("sk-input") + "</div>") + "</div>"; },
        generic: function () { return pHeader(2) + pTable(5, 4, true); }
    };

    function layoutFor(url) {
        var p = url.pathname.replace(/\/+$/, "") || "/";
        if (p === "/") { return ["home"]; }
        var first = p.split("/")[1];
        var pub = {
            introduction: "public-text", constitution: "public-book", "best-practices": "public-list", roster: "public-people",
            advocacies: "public-list", events: "public-events", "financial-dashboard": "public-finance",
            contact: "public-contact", achievements: "public-cards"
        };
        if (pub[first]) { return [pub[first], first]; }
        if (p === "/dashboard") { return ["overview"]; }
        if (p === "/financial-management") { return ["finance-overview"]; }
        if (/^\/financial\/(fundraising|sponsorships|membership-fees|expenses)$/.test(p)) { return ["ledger"]; }
        if (p === "/admin/events") { return ["events"]; }
        if (p === "/admin/notifications/dues") { return ["dues"]; }
        if (p === "/admin/notifications/warning" || p === "/change-password" || p === "/forgot-password") { return ["form-page"]; }
        if (p === "/exports") { return ["exports"]; }
        if (/^\/admin\/(members|users|audit-log|export-requests|notifications)$/.test(p)) { return ["table-page"]; }
        return ["generic"];
    }

    function render(url) {
        var pick = layoutFor(url);
        var portal = !!document.querySelector(".app-sidebar");
        var html = (LAYOUTS[pick[0]] || LAYOUTS.generic)(pick[1]);
        return '<div class="' + (portal ? "skp" : "sku") + ' sk-layout-' + pick[0] + '">' + html + "</div>";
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

    function show(url) {
        if (!shell) {
            shell = document.createElement("div");
            shell.className = "page-skeleton";
            shell.setAttribute("aria-hidden", "true");
            document.body.appendChild(shell);
        }
        shell.innerHTML = render(url);
        place(shell);
        shell.scrollTop = 0;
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

    function pageUrl(a, event) {
        if (event.defaultPrevented || event.button !== 0) { return null; }
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) { return null; }
        if (a.hasAttribute("download") || (a.target && a.target !== "_self")) { return null; }
        if ((a.getAttribute("href") || "").charAt(0) === "#") { return null; }
        var url;
        try { url = new URL(a.href, location.href); } catch (e) { return null; }
        if (url.origin !== location.origin) { return null; }
        if (url.pathname === location.pathname && url.search === location.search) { return null; }
        if (/\.(csv|xlsx|pdf|zip|png|jpe?g|webp)$/i.test(url.pathname)) { return null; }
        if (/\/(download|backup|logout)(\/|$)/.test(url.pathname)) { return null; }
        return url;
    }

    document.addEventListener("click", function (event) {
        var a = event.target.closest && event.target.closest("a[href]");
        var url = a && pageUrl(a, event);
        if (!url) { return; }
        clearTimeout(timer);
        timer = setTimeout(function () { show(url); }, DELAY);
    });
    window.addEventListener("pageshow", hide);
    window.addEventListener("pagehide", function () { clearTimeout(timer); });
})();
