(function () {
  // Load YouTube IFrame API ONLY on pages that actually mount #player
  // (avoids unnecessary third-party script requests on 184+ V1 archive pages).
  function initV1YoutubePlayer() {
    var playerEl = document.getElementById("player");
    if (!playerEl || window.__nbV1YtLoaded) return;
    window.__nbV1YtLoaded = true;

    var stopPlayAt = 2;
    var stopPlayTimer;
    var player;

    var tag = document.createElement("script");
    tag.src = "https://www.youtube.com/iframe_api";
    var firstScriptTag = document.getElementsByTagName("script")[0];
    if (firstScriptTag && firstScriptTag.parentNode) {
      firstScriptTag.parentNode.insertBefore(tag, firstScriptTag);
    } else if (document.head) {
      document.head.appendChild(tag);
    }

    window.onYouTubeIframeAPIReady = function () {
      player = new YT.Player("player", {
        height: "45",
        width: "100%",
        playerVars: { autoplay: 1, controls: 2, showinfo: 0, autohide: 2 },
        videoId: "e0UWT0dFSQE",
        events: {
          onReady: function (event) { event.target.playVideo(); },
          onStateChange: function (event) {
            clearTimeout(stopPlayTimer);
            if (event.data == YT.PlayerState.PLAYING) {
              var time = player.getCurrentTime();
              if (time + 0.4 < stopPlayAt) {
                var rate = player.getPlaybackRate();
                stopPlayTimer = setTimeout(function () {
                  player.pauseVideo();
                }, (stopPlayAt - time) / rate * 1000);
              }
            }
          }
        }
      });
    };
  }

  // Contextual 1-to-1 V1 Archive -> V2 Elite Portal Hub bridge.
  var REDIRECT_MAP = {
    "jvm-parameters-matrix-table": "java-and-java-performance-optimization",
    "private-cloud-solutions": "kubernetes-on-premise",
    "stackstorm": "cicd",
    "chef": "ansible",
    "newsql": "databases",
    "scaleway": "digitalocean",
    "xamarin": "dotnet",
    "dom": "javascript",
    "react": "javascript",
    "oauth": "securityascode",
    "digital-money": "finops",
    "aws-spain": "aws"
  };

  var V1_ONLY_SLUGS = {
    "AI and Future Operations": true,
    "Infrastructure as Code": true,
    "Security and Compliance": true,
    "kubernetes-newsletters": true,
    "uncategorized": true,
    "index": true,
    "": true
  };

  function resolveV2Path() {
    var pathname = (window.location && window.location.pathname) ? String(window.location.pathname) : "";
    var slug = pathname.replace(/^\/v1\/?/, "").replace(/^\/+|\/+$/g, "");
    if (!slug || slug.indexOf("/") !== -1) return "/";
    var decoded = slug;
    try { decoded = decodeURIComponent(slug); } catch (_) {}
    if (V1_ONLY_SLUGS[decoded]) return "/";
    var target = REDIRECT_MAP[decoded] || REDIRECT_MAP[slug] || decoded;
    return "/" + target + "/";
  }

  function syncV1ToV2Bridge() {
    var v2Path = resolveV2Path();
    var v2Url = "https://nubenetes.com" + v2Path;

    // Rewrite top/sidebar "Try Nubenetes V2" link to point straight to the matching V2 hub.
    var links = document.querySelectorAll("a[href]");
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      var href = a.getAttribute("href") || "";
      if (a.getAttribute("data-nb-v2-switch") === "1" || href === "https://nubenetes.com/") {
        a.setAttribute("data-nb-v2-switch", "1");
        a.setAttribute("href", v2Url);
      }
    }

    var contentArea = document.querySelector(".md-content__inner");
    var existing = document.getElementById("nb-v1-v2-bridge");
    if (v2Path === "/") {
      if (existing && existing.parentNode) existing.parentNode.removeChild(existing);
      return;
    }
    if (!contentArea) return;
    if (existing) {
      var existingBtn = existing.querySelector(".nb-v1-v2-bridge__btn");
      if (existingBtn) existingBtn.setAttribute("href", v2Url);
      return;
    }

    var h1 = contentArea.querySelector("h1");
    if (!h1 || !h1.parentNode) return;

    var bar = document.createElement("div");
    bar.id = "nb-v1-v2-bridge";
    bar.className = "nb-v1-v2-bridge";

    var label = document.createElement("span");
    label.className = "nb-v1-v2-bridge__label";
    label.appendChild(document.createTextNode("\u2728 Viewing the exhaustive "));
    var strong = document.createElement("strong");
    strong.textContent = "V1 Archive";
    label.appendChild(strong);

    var btn = document.createElement("a");
    btn.className = "nb-v1-v2-bridge__btn";
    btn.setAttribute("href", v2Url);
    btn.textContent = "\uD83D\uDE80 Open AI-Curated V2 Hub for this topic \u2192";

    bar.appendChild(label);
    bar.appendChild(btn);

    if (h1.nextSibling) h1.parentNode.insertBefore(bar, h1.nextSibling);
    else h1.parentNode.appendChild(bar);
  }

  function init() {
    initV1YoutubePlayer();
    syncV1ToV2Bridge();
  }

  if (typeof window.document$ !== "undefined" && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);
  } else {
    document.addEventListener("DOMContentLoaded", init);
  }
})();
