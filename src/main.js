async function invoke(cmd, args) {
  if (window.electron?.invoke) return await window.electron.invoke(cmd, args || {});
  if (window.__TAURI__?.invoke) return await window.__TAURI__.invoke(cmd, args || {});
  return null;
}

function convert(path) {
  if (window.electron?.convertFileSrc) return window.electron.convertFileSrc(path);
  if (window.__TAURI__?.convertFileSrc) return window.__TAURI__.convertFileSrc(path);
  return String(path || "");
}

function getExt(path) {
  const p = String(path || "");
  const ext = p.split(".").pop()?.toLowerCase() || "";
  if (ext === "jpg") return "jpeg";
  return ext;
}

function pickFileHtml(accept) {
  return new Promise((resolve) => {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = accept;
    input.style.display = "none";
    document.body.appendChild(input);
    input.addEventListener("change", () => {
      resolve(input.files && input.files[0] ? input.files[0] : null);
      input.remove();
    });
    input.click();
  });
}

function fileToDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function el(tag, cls) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  return e;
}
function notifyError(e, fallback) {
  let msg = '';
  if (e && typeof e === 'object' && 'message' in e) msg = String(e.message || fallback || 'Erro');
  else if (typeof e === 'string') msg = e;
  else msg = String(fallback || 'Erro');
  try { alert(msg); } catch {}
  try { console.error(e); } catch {}
  return msg;
}
window.addEventListener('error', (ev) => {
  notifyError(ev.error || ev.message, 'Erro inesperado');
});
window.addEventListener('unhandledrejection', (ev) => {
  notifyError(ev.reason, 'Erro inesperado');
});

window.chooseExe = async function() {
  try {
    let picked = null;
    if (window.electron?.pickFolder) {
      picked = await window.electron.pickFolder();
    }
    if (!picked) {
      if (window.electron?.dialogOpen) {
        picked = await window.electron.dialogOpen({ directory: true, multiple: false });
      } else if (window.__TAURI__?.dialog?.open) {
        picked = await window.__TAURI__.dialog.open({ directory: true, multiple: false });
      }
    }
    if (!picked) return;
    const baseDir = Array.isArray(picked) ? picked[0] : picked;
    try {
      await invoke("scan_games", { dirs: [baseDir] });
    } catch (err) {
      try {
        let exeFiles = [];
        if (window.electron?.readDir) {
          exeFiles = await window.electron.readDir(baseDir, { recursive: true });
        } else if (window.__TAURI__?.fs?.readDir) {
          const entries = await window.__TAURI__.fs.readDir(baseDir, { recursive: true });
          function walk(items) {
            for (const it of items) {
              if (it.children) walk(it.children);
              else if (String(it.path || "").toLowerCase().endsWith(".exe")) exeFiles.push(it.path);
            }
          }
          walk(entries);
        }
        if (exeFiles.length > 0) {
          await invoke("scan_games_files", { files: exeFiles });
        } else {
          throw new Error("Nenhum .exe encontrado nessa pasta");
        }
      } catch (e2) {
        const msg = (err && err.message) ? err.message : (e2 && e2.message) ? e2.message : "Erro ao escanear pasta";
        try { console.error(err || e2); } catch {}
        try { alert(msg); } catch {}
        return;
      }
    }
    // const list = document.getElementById("game-dirs-list");
    // const dirs = await invoke("get_game_dirs");
    // if (list) {
    //   list.innerHTML = "";
    //   dirs.forEach(d => {
    //     const li = document.createElement("li");
    //     li.className = "list-item";
    //     li.textContent = d;
    //     list.appendChild(li);
    //   });
    // }
  } catch (e) {
    notifyError(e, "Erro ao escanear pasta.");
  }
}

window.chooseExe = async function() {
  console.log("Iniciando chooseExe..."); // Log para debug
  try {
    // Verificação de Segurança
    if (!window.electron) {
      alert("ERRO CRÍTICO: window.electron não existe via preload.js!");
      console.error("window.electron is undefined");
      return;
    }

    let picked = null;
    if (window.electron.pickFolder) {
      console.log("Chamando pickFolder...");
      picked = await window.electron.pickFolder();
    }
    
    // Se o usuário cancelou a janela
    if (!picked) {
      console.log("Nenhuma pasta selecionada ou cancelado.");
      return;
    }

    console.log("Pasta escolhida:", picked);

    const baseDir = Array.isArray(picked) ? picked[0] : picked;
    
    // Tenta escanear
    try {
      alert("Escaneando pasta: " + baseDir); // Feedback visual
      await invoke("scan_games", { dirs: [baseDir] });
      alert("Escaneamento concluído!"); // Confirmação
    } catch (err) {
       // ... (Mantenha seu código de fallback de varredura manual aqui se quiser)
       throw err; // Relança o erro para o catch principal
    }

  } catch (e) {
    notifyError(e, "Erro ao escanear pasta.");
  }
}

async function loadGames() {
  const grid = document.getElementById("games-grid");
  if (!grid) return;
  const empty = document.getElementById("empty-state");
  grid.innerHTML = "";
  const games = await invoke("get_games");
  const totalEl = document.getElementById("total-games");
  if (totalEl) totalEl.textContent = Array.isArray(games) ? games.length : 0;
  if (!games || games.length === 0) {
    if (empty) empty.style.display = "block";
    return;
  }
  if (empty) empty.style.display = "none";
  for (const g of games) {
    const card = el("div", "card");
    const cover = el("div", "cover");
    if (g.cover_path) {
      const img = el("img");
      img.style.width = "100%";
      img.style.height = "100%";
      img.style.objectFit = "cover";
      img.src = convert(g.cover_path);
      cover.innerHTML = "";
      cover.appendChild(img);
    } else {
      let shot = null;
      try {
        const arr = JSON.parse(g.screenshots_paths || "[]");
        if (Array.isArray(arr) && arr.length > 0) shot = arr[0];
      } catch {}
      if (shot) {
        const img = el("img");
        img.style.width = "100%";
        img.style.height = "100%";
        img.style.objectFit = "cover";
        img.src = convert(shot);
        cover.innerHTML = "";
        cover.appendChild(img);
      } else {
        cover.classList.add("no-cover");
      }
    }
    const info = el("div", "info");
    const name = el("div", "name");
    name.textContent = g.name;
    const meta = el("div", "meta");
    const parts = [];
    if (g.genre) parts.push(g.genre);
    if (g.developer) parts.push(g.developer);
    meta.textContent = parts.join(" • ");
    const desc = el("div", "desc");
    if (g.description) {
      desc.textContent = g.description;
    } else {
      desc.textContent = "";
      desc.style.display = "none";
    }
    const play = el("button", "btn-play pulse-on-hover");
    play.innerHTML = "<span>Play</span>";
    play.style.marginTop = "8px";
    play.addEventListener("click", async () => {
      try {
        const ok = await invoke("launch_game", { id: g.id, exe_path: g.exe_path });
        if (!ok) alert("Falha ao iniciar o jogo.");
      } catch (e) {
        notifyError(e, "Erro ao iniciar jogo.");
      }
    });
    info.appendChild(name);
    info.appendChild(meta);
    info.appendChild(desc);
    info.appendChild(play);
    card.appendChild(cover);
    card.appendChild(info);
    grid.appendChild(card);
  }
}
function applyTheme() {
  const theme = localStorage.getItem("theme") || "vaporwave";
  document.body.setAttribute("data-theme", theme);
}
function setTheme(theme) {
  localStorage.setItem("theme", theme);
  applyTheme();
}
window.setTheme = setTheme;
applyTheme();
const actions = document.querySelector(".actions");
async function injectGlobalCss() {
  document.body.setAttribute("data-theme", localStorage.getItem("theme") || "vaporwave");
  try {
    const path = "c:\\nexus-launcher\\estilokuro";
    if (window.electron?.readBinaryFile) {
      const bytes = await window.electron.readBinaryFile(path);
      if (bytes && bytes.length) {
        const css = new TextDecoder('utf-8').decode(bytes);
        const styleTag = document.createElement("style");
        styleTag.textContent = css;
        document.head.appendChild(styleTag);
      }
    }
  } catch {}
  try {
    const bgKur = localStorage.getItem("customBgKuronami");
    const bgVap = localStorage.getItem("customBgVaporwave");
    if (bgKur) {
      const url = convert(bgKur);
      document.documentElement.style.setProperty('--custom-bg-kuronami', `url('${url}')`);
    } else {
      document.documentElement.style.removeProperty('--custom-bg-kuronami');
    }
    if (bgVap) {
      const url2 = convert(bgVap);
      document.documentElement.style.setProperty('--custom-bg-vaporwave', `url('${url2}')`);
    } else {
      document.documentElement.style.removeProperty('--custom-bg-vaporwave');
    }
  } catch {}
  try {
    const mode = localStorage.getItem("backgroundMode") || "image";
    const bc = document.querySelector(".background-container");
    const ag = document.querySelector(".animated-gradient");
    if (mode === "colors") {
      if (bc) bc.style.display = "none";
      if (ag) ag.style.display = "block";
    } else {
      if (bc) bc.style.display = "block";
      if (ag) ag.style.display = "block";
    }
  } catch {}
}
function ensureBaseLayers() {
  if (!document.getElementById("particles-canvas")) {
    const c = document.createElement("canvas");
    c.id = "particles-canvas";
    document.body.appendChild(c);
  }
  if (!document.querySelector(".animated-gradient")) {
    const g = document.createElement("div");
    g.className = "animated-gradient";
    document.body.appendChild(g);
  }
  if (!document.querySelector(".background-container")) {
    const bc = document.createElement("div");
    bc.className = "background-container";
    const bi = document.createElement("div");
    bi.className = "background-image";
    const bo = document.createElement("div");
    bo.className = "background-overlay";
    bc.appendChild(bi);
    bc.appendChild(bo);
    document.body.appendChild(bc);
  }
  if (!document.getElementById("loading-screen")) {
    const ls = document.createElement("div");
    ls.className = "loading-screen";
    ls.id = "loading-screen";
    const lc = document.createElement("div");
    lc.className = "loading-content";
    const rings = document.createElement("div");
    rings.className = "loader-rings";
    rings.appendChild(document.createElement("div")).className = "ring";
    rings.appendChild(document.createElement("div")).className = "ring";
    rings.appendChild(document.createElement("div")).className = "ring";
    const title = document.createElement("h1");
    title.className = "loading-title glitch";
    title.setAttribute("data-text", "NEXUS");
    title.textContent = "NEXUS";
    const sub = document.createElement("p");
    sub.className = "loading-subtitle";
    sub.textContent = "Initializing quantum core...";
    const bar = document.createElement("div");
    bar.className = "loading-bar";
    const prog = document.createElement("div");
    prog.className = "loading-progress";
    bar.appendChild(prog);
    lc.appendChild(rings);
    lc.appendChild(title);
    lc.appendChild(sub);
    lc.appendChild(bar);
    ls.appendChild(lc);
    document.body.appendChild(ls);
    setTimeout(() => ls.classList.add("hidden"), 1500);
  }
}
(async () => {
  await injectGlobalCss();
  function bindWindowControls() {
    const minBtn = document.getElementById("win-min");
    const maxBtn = document.getElementById("win-max");
    const closeBtn = document.getElementById("win-close");
    const fullBtn = document.getElementById("win-full");
    if (minBtn && window.electron?.windowMinimize) {
      minBtn.onclick = () => window.electron.windowMinimize();
    }
    if (maxBtn && window.electron?.windowMaximizeOrRestore) {
      maxBtn.onclick = () => window.electron.windowMaximizeOrRestore();
    }
    if (closeBtn && window.electron?.windowClose) {
      closeBtn.onclick = () => window.electron.windowClose();
    }
    if (fullBtn && window.electron?.windowToggleFullscreen) {
      fullBtn.onclick = () => window.electron.windowToggleFullscreen();
    }
  }
  window.setBackgroundImage = async function(path) {
    try {
      if (!path) return;
      const currentTheme = localStorage.getItem("theme") || "vaporwave";
      if (currentTheme === "kuronami") {
        localStorage.setItem("customBgKuronami", path);
        const url = convert(path);
        document.documentElement.style.setProperty('--custom-bg-kuronami', `url('${url}')`);
      } else {
        localStorage.setItem("customBgVaporwave", path);
        const url = convert(path);
        document.documentElement.style.setProperty('--custom-bg-vaporwave', `url('${url}')`);
      }
    } catch {}
  };
  window.setBackgroundMode = function(mode) {
    localStorage.setItem("backgroundMode", mode === "colors" ? "colors" : "image");
    const bc = document.querySelector(".background-container");
    const ag = document.querySelector(".animated-gradient");
    if (mode === "colors") {
      if (bc) bc.style.display = "none";
      if (ag) ag.style.display = "block";
    } else {
      if (bc) bc.style.display = "block";
      if (ag) ag.style.display = "block";
    }
  };
  const app = document.getElementById("app");
  const navButtons = document.querySelectorAll(".actions [data-view]");
  async function readView(name) {
    try {
      const resp = await fetch(`./views/${name}.html`, { cache: "no-store" });
      if (resp.ok) return await resp.text();
    } catch {}
    return "";
  }
  async function loadView(name) {
    const html = await readView(name);
    if (html && app) {
      app.innerHTML = html;
      const v = app.querySelector(".view");
      if (v) v.classList.add("active");
      if (name === "library") {
        await loadGames();
        const scanBtn = document.getElementById("scan-games");
        const updateBtn = document.getElementById("update-metadata");
        const startScan = document.getElementById("start-scan");
        const header = document.querySelector(".view-header");
        if (!scanBtn && header) {
          const btn = el("button", "btn-primary pulse-on-hover");
          btn.id = "scan-games";
          btn.innerHTML = "<span>Escanear Jogos</span>";
          header.appendChild(btn);
        }
        if (updateBtn) {
          updateBtn.addEventListener("click", async () => {
            try {
              await invoke("update_metadata", {});
              await loadGames();
              alert("Metadados atualizados!");
            } catch (e) {
              notifyError(e, "Erro ao atualizar metadados.");
            }
          });
        }
        const bindScan = (btn) => {
          if (!btn) return;
          btn.addEventListener("click", async () => {
            try {
              let dirs = null;
              if (window.electron?.dialogOpen) {
                dirs = await window.electron.dialogOpen({ multiple: true, directory: true });
              } else if (window.__TAURI__?.dialog?.open) {
                dirs = await window.__TAURI__.dialog.open({ multiple: true, directory: true });
              }
              if (dirs && dirs.length) {
                const added = await invoke("scan_games", { dirs });
                alert(`${added} jogos encontrados!`);
                await loadGames();
              }
            } catch (e) {
              console.error(e);
            }
          });
        };
        bindScan(scanBtn);
        bindScan(startScan);
      }
      
      if (name === "settings") {
         const addDirBtn = document.getElementById("add-game-dir");
         // if (addDirBtn) addDirBtn.addEventListener("click", window.chooseExe); // Moved logic below

         const pickExeBtn = document.getElementById("pick-exe-file");
         if (pickExeBtn) pickExeBtn.addEventListener("click", window.chooseExeFile);

        const refreshBtn = document.getElementById("refresh-game-dirs");
        const loadDirs = async () => {
             const list = document.getElementById("game-dirs-list");
             if (!list) return;
             const dirs = await invoke("get_game_dirs");
             if (dirs) {
                 list.innerHTML = "";
                 dirs.forEach(d => {
                    const li = document.createElement("li");
                    li.className = "list-item";
                    li.style.display = "flex";
                    li.style.justifyContent = "space-between";
                    li.style.alignItems = "center";
                    
                    const span = document.createElement("span");
                    span.textContent = d;
                    
                    const delBtn = document.createElement("button");
                    delBtn.className = "btn-secondary";
                    delBtn.style.padding = "4px 8px";
                    delBtn.style.fontSize = "0.8em";
                    delBtn.style.minWidth = "auto";
                    delBtn.textContent = "✕";
                    delBtn.title = "Remover pasta";
                    delBtn.onclick = async () => {
                        if (confirm("Remover esta pasta da lista de monitoramento?")) {
                            await invoke("remove_game_dir", { path: d });
                            await loadDirs();
                        }
                    };
                    
                    li.appendChild(span);
                    li.appendChild(delBtn);
                    list.appendChild(li);
                 });
                 if (dirs.length === 0) {
                     const li = document.createElement("li");
                     li.style.padding = "12px";
                     li.style.textAlign = "center";
                     li.style.opacity = "0.5";
                     li.textContent = "Nenhuma pasta monitorada";
                     list.appendChild(li);
                 }
             }
        };

        if (refreshBtn) {
            refreshBtn.addEventListener("click", loadDirs);
        }
        
        // Religa o botão para abrir Explorer e atualizar lista
         if (addDirBtn) {
             addDirBtn.onclick = async () => {
                 await window.chooseExe();
                 await loadDirs();
             };
         }
         
         // Load initially
         loadDirs();

        const modeColors = document.getElementById("bg-mode-colors");
        const modeImage = document.getElementById("bg-mode-image");
        const chooseDefault = document.getElementById("bg-choose-default");
        const chooseFile = document.getElementById("bg-choose-file");
        if (modeColors) modeColors.addEventListener("click", () => window.setBackgroundMode("colors"));
        if (modeImage) modeImage.addEventListener("click", () => window.setBackgroundMode("image"));
        if (chooseDefault) chooseDefault.addEventListener("click", () => {
          localStorage.removeItem("customBgKuronami");
          localStorage.removeItem("customBgVaporwave");
          document.documentElement.style.removeProperty('--custom-bg-kuronami');
          document.documentElement.style.removeProperty('--custom-bg-vaporwave');
        });
        if (chooseFile) chooseFile.addEventListener("click", async () => {
          try {
            let fp = null;
            if (window.electron?.dialogOpen) {
              const res = await window.electron.dialogOpen({ multiple: false, directory: false, filters: [{ name: "Imagens", extensions: ["png","jpg","jpeg","webp"] }] });
              fp = Array.isArray(res) ? res[0] : res;
            } else {
              const fileObj = await pickFileHtml("image/png,image/jpeg,image/webp");
              if (fileObj) {
                const url = await fileToDataUrl(fileObj);
                const currentTheme = localStorage.getItem("theme") || "vaporwave";
                if (currentTheme === "kuronami") {
                  localStorage.setItem("customBgKuronami", "");
                  document.documentElement.style.setProperty('--custom-bg-kuronami', `url('${url}')`);
                } else {
                  localStorage.setItem("customBgVaporwave", "");
                  document.documentElement.style.setProperty('--custom-bg-vaporwave', `url('${url}')`);
                }
                return;
              }
            }
            if (fp) {
              await window.setBackgroundImage(fp);
            }
          } catch {}
        });
        
        const igdbIdInput = document.getElementById("igdb-client-id");
        const igdbSecretInput = document.getElementById("igdb-client-secret");
        const igdbSaveBtn = document.getElementById("save-igdb");
        const updateMetaBtn = document.getElementById("update-metadata");
        try {
          const creds = await invoke("get_igdb_credentials", {});
          if (creds) {
            if (igdbIdInput) igdbIdInput.value = creds.client_id || "";
            if (igdbSecretInput) igdbSecretInput.value = creds.client_secret || "";
          }
        } catch {}
        if (igdbSaveBtn) {
          igdbSaveBtn.addEventListener("click", async () => {
            try {
              const client_id = igdbIdInput?.value || "";
              const client_secret = igdbSecretInput?.value || "";
              await invoke("set_igdb_credentials", { client_id, client_secret });
              alert("IGDB atualizado. Agora clique em Atualizar Capas.");
            } catch (e) {
              notifyError(e, "Erro ao salvar credenciais IGDB.");
            }
          });
        }
        if (updateMetaBtn) {
          updateMetaBtn.addEventListener("click", async () => {
            try {
              await invoke("update_metadata", {});
              await loadGames();
              alert("Capas e descrições atualizadas!");
            } catch (e) {
              notifyError(e, "Erro ao atualizar metadados.");
            }
          });
        }

        const manualBtn = document.getElementById("add-exe-manual");
        const manualInput = document.getElementById("manual-exe-path");
        if (manualBtn && manualInput) {
            manualBtn.addEventListener("click", async () => {
                const path = manualInput.value.trim();
                if (path) {
                     // Remove quotes if user copied as path
                     const cleanPath = path.replace(/^"|"$/g, '');
                     const added = await invoke("scan_games_files", { files: [cleanPath] });
                     if (added > 0) {
                        alert(`${added} jogo(s) adicionado(s)!`);
                     } else {
                        alert("Nenhum jogo válido encontrado ou já existe.");
                     }
                     manualInput.value = "";
                }
            });
        }
      }
      if (name === "profile") {
        const ring = document.querySelector(".avatar-ring");
        const dataUrl = localStorage.getItem("avatarDataUrl");
        const path = localStorage.getItem("avatarPath");
        let prof = null;
        try {
          prof = await invoke("get_profile", {});
        } catch {}
        const avatarPathCfg = prof && prof.avatar_path ? prof.avatar_path : "";
        if (ring && (dataUrl || avatarPathCfg || path)) {
          const src = dataUrl || convert(avatarPathCfg || path);
          ring.style.backgroundImage = `url('${src}')`;
          ring.style.backgroundSize = "cover";
          ring.style.backgroundPosition = "center";
          ring.style.backgroundRepeat = "no-repeat";
        }
        const nameEl = document.getElementById("profile-name");
        const nameInput = document.getElementById("profile-name-input");
        const saveBtn = document.getElementById("save-profile");
        const currentName = (prof && prof.name) ? prof.name : "Usuário";
        if (nameEl) nameEl.textContent = currentName;
        if (nameInput) nameInput.value = currentName;
        if (saveBtn) {
          saveBtn.addEventListener("click", async () => {
            try {
              const newName = (nameInput?.value || "").trim() || "Usuário";
              const ok = await invoke("set_profile_name", { name: newName });
              if (ok) {
                if (nameEl) nameEl.textContent = newName;
              } else {
                alert("Falha ao salvar nome.");
              }
            } catch (e) {
              notifyError(e, "Erro ao salvar nome.");
            }
          });
        }
        const choose = document.getElementById("choose-avatar");
        if (choose) {
          choose.addEventListener("click", async () => {
            try {
              let pickedPath = null;
              let pickedDataUrl = null;
              if (window.electron?.dialogOpen) {
                const fp = await window.electron.dialogOpen({ multiple: false, directory: false, filters: [{ name: "Imagens", extensions: ["png","jpg","jpeg","webp"] }] });
                if (fp) {
                  pickedPath = Array.isArray(fp) ? fp[0] : fp;
                }
              }
              if (!pickedPath) {
                const fileObj = await pickFileHtml("image/png,image/jpeg,image/webp");
                if (fileObj) {
                  pickedDataUrl = await fileToDataUrl(fileObj);
                }
              }
              if (pickedDataUrl) {
                localStorage.setItem("avatarDataUrl", pickedDataUrl);
                localStorage.removeItem("avatarPath");
                if (ring) {
                  ring.style.backgroundImage = `url('${pickedDataUrl}')`;
                  ring.style.backgroundSize = "cover";
                  ring.style.backgroundPosition = "center";
                  ring.style.backgroundRepeat = "no-repeat";
                }
              } else if (pickedPath) {
                try {
                  const ext = getExt(pickedPath);
                  let bytes = null;
                  if (window.electron?.readBinaryFile) {
                    bytes = await window.electron.readBinaryFile(pickedPath);
                  } else if (window.__TAURI__?.fs?.readBinaryFile) {
                    bytes = await window.__TAURI__.fs.readBinaryFile(pickedPath);
                  }
                  const base64 = btoa(Array.from(new Uint8Array(bytes)).map(b => String.fromCharCode(b)).join(""));
                  const dataUrl = `data:image/${ext};base64,${base64}`;
                  localStorage.setItem("avatarPath", pickedPath);
                  localStorage.setItem("avatarDataUrl", dataUrl);
                  if (ring) {
                    ring.style.backgroundImage = `url('${dataUrl}')`;
                    ring.style.backgroundSize = "cover";
                    ring.style.backgroundPosition = "center";
                    ring.style.backgroundRepeat = "no-repeat";
                  }
                } catch {
                  localStorage.setItem("avatarPath", pickedPath);
                  localStorage.removeItem("avatarDataUrl");
                  if (ring) {
                    ring.style.backgroundImage = `url('${convert(pickedPath)}')`;
                    ring.style.backgroundSize = "cover";
                    ring.style.backgroundPosition = "center";
                    ring.style.backgroundRepeat = "no-repeat";
                  }
                }
              }
            } catch {}
          });
        }
      }
    }
  }
  navButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      navButtons.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      loadView(btn.getAttribute("data-view"));
    });
  });
  ensureBaseLayers();
  bindWindowControls();
  await loadView("library");
})();
