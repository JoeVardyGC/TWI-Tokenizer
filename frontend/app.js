/**
 * Twi NLP Tokenizer Playground - Frontend Logic
 */

document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const twiInput = document.getElementById("twi-input");
  const tokenizeBtn = document.getElementById("tokenize-btn");
  const clearBtn = document.getElementById("clear-btn");
  const tokensStream = document.getElementById("tokens-stream");
  const tokenCountBadge = document.getElementById("token-count-badge");
  const latencyBadge = document.getElementById("latency-badge");
  const optCompounds = document.getElementById("opt-compounds");
  const tokenInspector = document.getElementById("token-inspector");
  const inspectorContent = document.getElementById("inspector-content");
  const closeInspector = document.getElementById("close-inspector");

  const pillRule = document.getElementById("pill-rule");
  const pillBpe = document.getElementById("pill-bpe");
  const radioEngines = document.querySelectorAll('input[name="engine"]');

  const corpusSearch = document.getElementById("corpus-search");
  const corpusCategoryFilter = document.getElementById("corpus-category-filter");
  const corpusTableBody = document.getElementById("corpus-table-body");

  const runEvalBtn = document.getElementById("run-eval-btn");
  const evalTableBody = document.getElementById("eval-table-body");
  const metricAcc = document.getElementById("metric-acc");
  const metricPrec = document.getElementById("metric-prec");
  const metricRec = document.getElementById("metric-rec");
  const metricF1 = document.getElementById("metric-f1");
  const metricLatency = document.getElementById("metric-latency");

  let currentTokens = [];
  let corpusData = [];

  // -------------------------------------------------------------------------
  // Engine Selector Toggle
  // -------------------------------------------------------------------------
  radioEngines.forEach((radio) => {
    radio.addEventListener("change", () => {
      if (radio.value === "rule") {
        pillRule.classList.add("active");
        pillBpe.classList.remove("active");
      } else {
        pillBpe.classList.add("active");
        pillRule.classList.remove("active");
      }
      triggerTokenize();
    });
  });

  // -------------------------------------------------------------------------
  // Quick Insert Special Vowels
  // -------------------------------------------------------------------------
  document.querySelectorAll(".vowel-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const char = btn.getAttribute("data-char");
      const start = twiInput.selectionStart;
      const end = twiInput.selectionEnd;
      const text = twiInput.value;
      twiInput.value = text.substring(0, start) + char + text.substring(end);
      twiInput.focus();
      twiInput.selectionStart = twiInput.selectionEnd = start + char.length;
      triggerTokenize();
    });
  });

  // -------------------------------------------------------------------------
  // Presets
  // -------------------------------------------------------------------------
  document.querySelectorAll(".preset-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      twiInput.value = chip.getAttribute("data-text");
      triggerTokenize();
    });
  });

  // -------------------------------------------------------------------------
  // Clear Button
  // -------------------------------------------------------------------------
  clearBtn.addEventListener("click", () => {
    twiInput.value = "";
    tokensStream.innerHTML = '<div class="empty-state">Enter Twi text above to generate token stream.</div>';
    tokenCountBadge.innerHTML = "Tokens: <b>0</b>";
    latencyBadge.innerHTML = "Speed: <b>0.00 ms</b>";
    tokenInspector.classList.add("hidden");
    currentTokens = [];
  });

  // -------------------------------------------------------------------------
  // Tokenize Execution (API Call with Client-side Fallback)
  // -------------------------------------------------------------------------
  async function triggerTokenize() {
    const text = twiInput.value.trim();
    if (!text) {
      tokensStream.innerHTML = '<div class="empty-state">Enter Twi text above to generate token stream.</div>';
      tokenCountBadge.innerHTML = "Tokens: <b>0</b>";
      latencyBadge.innerHTML = "Speed: <b>0.00 ms</b>";
      return;
    }

    const selectedEngine = document.querySelector('input[name="engine"]:checked').value;
    const preserveCompounds = optCompounds.checked;

    try {
      const resp = await fetch("/api/v1/tokenize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: text,
          engine: selectedEngine,
          preserve_compounds: preserveCompounds,
        }),
      });

      if (resp.ok) {
        const data = await resp.json();
        renderTokens(data);
      } else {
        fallbackTokenize(text, preserveCompounds);
      }
    } catch (e) {
      // Offline fallback
      fallbackTokenize(text, preserveCompounds);
    }
  }

  // Client-side Javascript regex fallback
  function fallbackTokenize(text, preserveCompounds) {
    const start = performance.now();
    const twiLetters = "ɛɔƐƆ";
    let pattern;
    if (preserveCompounds) {
      pattern = new RegExp(`(?:GH[₵¢]|[$€£¥₵¢])|[0-9]+(?:\\.[0-9]+)?|[A-Za-z${twiLetters}]+(?:(?:['’]|-(?=[A-Za-z${twiLetters}]))[A-Za-z${twiLetters}]+)*|[^\\sA-Za-z${twiLetters}0-9]`, "g");
    } else {
      pattern = new RegExp(`(?:GH[₵¢]|[$€£¥₵¢])|[0-9]+(?:\\.[0-9]+)?|[A-Za-z${twiLetters}]+(?:['’][A-Za-z${twiLetters}]+)*|[^\\sA-Za-z${twiLetters}0-9]`, "g");
    }

    const tokens = text.match(pattern) || [];
    const elapsed = performance.now() - start;

    renderTokens({
      engine: "rule",
      text: text,
      tokens: tokens,
      latency_ms: elapsed,
      token_details: tokens.map((tok) => {
        const hasTwi = /[ɛɔƐƆ]/.test(tok);
        let cat = "standard_word";
        if (tok.startsWith("GH") || /[$€£¥₵¢]/.test(tok)) cat = "currency";
        else if (/\./.test(tok) && !isNaN(tok)) cat = "decimal";
        else if (!isNaN(tok)) cat = "number";
        else if (/^[^A-Za-zɛɔƐƆ0-9\s]+$/.test(tok)) cat = "punctuation";
        else if (hasTwi) cat = "twi_word";
        return { token: tok, category: cat, has_twi_vowel: hasTwi, is_numeric: !isNaN(tok) };
      }),
    });
  }

  function renderTokens(data) {
    currentTokens = data.tokens || [];
    tokensStream.innerHTML = "";

    tokenCountBadge.innerHTML = `Tokens: <b>${currentTokens.length}</b>`;
    latencyBadge.innerHTML = `Speed: <b>${data.latency_ms.toFixed(3)} ms</b>`;

    if (currentTokens.length === 0) {
      tokensStream.innerHTML = '<div class="empty-state">No tokens generated.</div>';
      return;
    }

    const details = data.token_details || [];

    currentTokens.forEach((tok, idx) => {
      const info = details[idx] || {};
      const cat = info.category || "standard_word";
      const catClass = `cat-${cat.replace("_", "-")}`;

      const chip = document.createElement("div");
      chip.className = `token-chip ${catClass}`;
      chip.innerHTML = `<span class="token-text">${escapeHtml(tok)}</span><span class="token-idx">#${idx + 1}</span>`;

      chip.addEventListener("click", () => {
        showTokenInspector(tok, idx + 1, info);
      });

      tokensStream.appendChild(chip);
    });
  }

  function showTokenInspector(token, index, info) {
    tokenInspector.classList.remove("hidden");
    const codePoints = Array.from(token).map((c) => `U+${c.charCodeAt(0).toString(16).toUpperCase().padStart(4, "0")}`).join(" ");
    inspectorContent.innerHTML = `
      <div><strong>Token:</strong> <code>${escapeHtml(token)}</code></div>
      <div><strong>Position:</strong> #${index}</div>
      <div><strong>Category:</strong> <code>${info.category || "N/A"}</code></div>
      <div><strong>Has Twi Vowels:</strong> ${info.has_twi_vowel ? "Yes (ɛ/ɔ)" : "No"}</div>
      <div><strong>Unicode Points:</strong> <code>${codePoints}</code></div>
    `;
  }

  closeInspector.addEventListener("click", () => {
    tokenInspector.classList.add("hidden");
  });

  // Debounced input
  let typingTimer;
  twiInput.addEventListener("input", () => {
    clearTimeout(typingTimer);
    typingTimer = setTimeout(triggerTokenize, 150);
  });
  tokenizeBtn.addEventListener("click", triggerTokenize);
  optCompounds.addEventListener("change", triggerTokenize);

  // -------------------------------------------------------------------------
  // Corpus Explorer (Paginated: 10 per page + View More)
  // -------------------------------------------------------------------------
  const viewMoreCorpusBtn = document.getElementById("view-more-corpus-btn");
  const corpusCountStatus = document.getElementById("corpus-count-status");
  let corpusLimit = 10;
  let currentFilteredCorpus = [];

  async function loadCorpus() {
    try {
      const resp = await fetch("/api/v1/corpus");
      if (resp.ok) {
        const data = await resp.json();
        corpusData = data.corpus || [];
        currentFilteredCorpus = corpusData;
        corpusLimit = 10;
        renderCorpusTable();
      }
    } catch (e) {
      console.warn("Could not load corpus from API:", e);
    }
  }

  function renderCorpusTable() {
    corpusTableBody.innerHTML = "";
    const total = currentFilteredCorpus.length;

    if (total === 0) {
      corpusTableBody.innerHTML = '<tr><td colspan="4" style="text-align: center; color: var(--text-muted); padding: 20px;">No matching sentences found.</td></tr>';
      if (corpusCountStatus) corpusCountStatus.textContent = "Showing 0 sentences";
      if (viewMoreCorpusBtn) {
        viewMoreCorpusBtn.style.display = "none";
      }
      return;
    }

    const visibleRows = currentFilteredCorpus.slice(0, corpusLimit);

    visibleRows.forEach((row) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${row.id}</td>
        <td><span class="cat-pill ${row.category}">${row.category}</span></td>
        <td><strong>${escapeHtml(row.text)}</strong></td>
        <td><button class="btn secondary small load-row-btn" data-text="${escapeHtml(row.text)}">Load Text</button></td>
      `;
      corpusTableBody.appendChild(tr);
    });

    // Update Showing count text
    if (corpusCountStatus) {
      corpusCountStatus.textContent = `Showing ${visibleRows.length.toLocaleString()} of ${total.toLocaleString()} sentences`;
    }

    // Update or hide View More button
    if (viewMoreCorpusBtn) {
      if (corpusLimit >= total) {
        viewMoreCorpusBtn.style.display = "inline-flex";
        viewMoreCorpusBtn.disabled = true;
        viewMoreCorpusBtn.textContent = "✓ All Sentences Displayed";
      } else {
        viewMoreCorpusBtn.style.display = "inline-flex";
        viewMoreCorpusBtn.disabled = false;
        const remaining = total - corpusLimit;
        const nextBatch = Math.min(10, remaining);
        viewMoreCorpusBtn.textContent = `➕ View More (+${nextBatch})`;
      }
    }

    // Attach load handlers
    document.querySelectorAll(".load-row-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        twiInput.value = btn.getAttribute("data-text");
        triggerTokenize();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });
  }

  if (viewMoreCorpusBtn) {
    viewMoreCorpusBtn.addEventListener("click", () => {
      corpusLimit += 10;
      renderCorpusTable();
    });
  }

  corpusSearch.addEventListener("input", filterCorpus);
  corpusCategoryFilter.addEventListener("change", filterCorpus);

  function filterCorpus() {
    const q = corpusSearch.value.toLowerCase().trim();
    const cat = corpusCategoryFilter.value;
    currentFilteredCorpus = corpusData.filter((r) => {
      const matchQ = !q || r.text.toLowerCase().includes(q);
      const matchCat = !cat || r.category === cat;
      return matchQ && matchCat;
    });
    corpusLimit = 10;
    renderCorpusTable();
  }

  // -------------------------------------------------------------------------
  // Live Evaluation Benchmark
  // -------------------------------------------------------------------------
  runEvalBtn.addEventListener("click", async () => {
    runEvalBtn.textContent = "Running...";
    runEvalBtn.disabled = true;

    try {
      const resp = await fetch("/api/v1/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ preserve_compounds: optCompounds.checked }),
      });

      if (resp.ok) {
        const data = await resp.json();
        metricAcc.textContent = `${data.accuracy_pct}%`;
        metricPrec.textContent = `${data.precision_pct}%`;
        metricRec.textContent = `${data.recall_pct}%`;
        metricF1.textContent = `${data.f1_pct}%`;
        metricLatency.textContent = `${data.avg_latency_ms.toFixed(3)} ms`;

        renderEvalTable(data.items || []);
      }
    } catch (e) {
      console.error("Evaluation error:", e);
    } finally {
      runEvalBtn.textContent = "Run Live Benchmark";
      runEvalBtn.disabled = false;
    }
  });

  function renderEvalTable(items) {
    evalTableBody.innerHTML = "";
    items.forEach((item) => {
      const tr = document.createElement("tr");
      const statusClass = item.exact ? "success" : "error";
      const statusText = item.exact ? "PASS" : "FAIL";
      tr.innerHTML = `
        <td>${item.id}</td>
        <td><span class="status-tag ${statusClass}">${statusText}</span></td>
        <td><strong>${item.f1}%</strong></td>
        <td>${escapeHtml(item.text)}</td>
        <td style="color: var(--text-muted); font-size: 0.8rem;">${escapeHtml(item.note || "")}</td>
      `;
      evalTableBody.appendChild(tr);
    });
  }

  // -------------------------------------------------------------------------
  // Export Handlers
  // -------------------------------------------------------------------------
  document.querySelectorAll(".export-btn[data-format]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const format = btn.getAttribute("data-format");
      exportTokens(format);
    });
  });

  document.getElementById("copy-tokens-btn").addEventListener("click", () => {
    if (currentTokens.length === 0) return;
    navigator.clipboard.writeText(JSON.stringify(currentTokens, null, 2));
    const originalText = document.getElementById("copy-tokens-btn").textContent;
    document.getElementById("copy-tokens-btn").textContent = "✓ Copied!";
    setTimeout(() => {
      document.getElementById("copy-tokens-btn").textContent = originalText;
    }, 1500);
  });

  function exportTokens(format) {
    if (currentTokens.length === 0) {
      alert("No tokens to export! Please enter some Twi text first.");
      return;
    }

    let content = "";
    let filename = `twi_tokens.${format}`;
    let mimeType = "text/plain";

    if (format === "json") {
      content = JSON.stringify({ num_tokens: currentTokens.length, tokens: currentTokens }, null, 2);
      mimeType = "application/json";
    } else if (format === "csv") {
      content = "index,token\n" + currentTokens.map((t, i) => `${i + 1},"${t.replace(/"/g, '""')}"`).join("\n");
      mimeType = "text/csv";
    } else if (format === "conllu") {
      content = "# newdoc\n# newpar\n" + currentTokens.map((t, i) => `${i + 1}\t${t}\t_\t_\t_\t_\t_\t_\t_\t_`).join("\n");
      filename = "twi_tokens.conllu";
    }

    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  // Copy code snippet buttons
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-target");
      const text = document.getElementById(targetId).innerText;
      navigator.clipboard.writeText(text);
      btn.textContent = "Copied!";
      setTimeout(() => { btn.textContent = "Copy"; }, 1500);
    });
  });

  function escapeHtml(str) {
    if (!str) return "";
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  // -------------------------------------------------------------------------
  // Dataset Upload & Custom Model Training
  // -------------------------------------------------------------------------
  const dropzone = document.getElementById("dataset-dropzone");
  const fileInput = document.getElementById("dataset-file-input");
  const browseBtn = document.getElementById("browse-file-btn");
  const fileInfoBar = document.getElementById("file-info-bar");
  const selectedFileName = document.getElementById("selected-file-name");
  const selectedFileSize = document.getElementById("selected-file-size");
  const removeFileBtn = document.getElementById("remove-file-btn");
  const rawDatasetTextarea = document.getElementById("raw-dataset-textarea");
  const vocabSizeInput = document.getElementById("vocab-size-input");
  const detectedSentenceCount = document.getElementById("detected-sentence-count");
  const trainModelBtn = document.getElementById("train-model-btn");
  const trainingProgressBox = document.getElementById("training-progress-box");
  const trainResultsBox = document.getElementById("train-results-box");
  const resTrainTime = document.getElementById("res-train-time");
  const resSentCount = document.getElementById("res-sent-count");
  const resVocabCount = document.getElementById("res-vocab-count");
  const resMergeCount = document.getElementById("res-merge-count");
  const resSampleInput = document.getElementById("res-sample-input");
  const resSampleTokens = document.getElementById("res-sample-tokens");

  let uploadedFileContent = "";
  let uploadedFileName = "";

  dropzone.addEventListener("click", (e) => {
    if (e.target !== removeFileBtn && !removeFileBtn.contains(e.target)) {
      fileInput.click();
    }
  });

  browseBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    fileInput.click();
  });

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (file) handleFileSelected(file);
  });

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });

  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
  });

  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file) handleFileSelected(file);
  });

  function handleFileSelected(file) {
    uploadedFileName = file.name;
    selectedFileName.textContent = file.name;
    selectedFileSize.textContent = `${(file.size / 1024).toFixed(1)} KB`;
    fileInfoBar.classList.remove("hidden");

    const reader = new FileReader();
    reader.onload = (event) => {
      uploadedFileContent = event.target.result;
      updateSentenceCount();
    };
    reader.readAsText(file, "UTF-8");
  }

  removeFileBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    uploadedFileContent = "";
    uploadedFileName = "";
    fileInput.value = "";
    fileInfoBar.classList.add("hidden");
    updateSentenceCount();
  });

  rawDatasetTextarea.addEventListener("input", updateSentenceCount);
  rawDatasetTextarea.addEventListener("paste", () => {
    setTimeout(updateSentenceCount, 50);
  });

  function updateSentenceCount() {
    let text = uploadedFileContent || rawDatasetTextarea.value;
    let count = 0;
    if (text) {
      count = text.split("\n").filter((l) => l.trim().length > 0).length;
    }
    detectedSentenceCount.textContent = count.toLocaleString();
  }

  trainModelBtn.addEventListener("click", async () => {
    const textContent = (uploadedFileContent || rawDatasetTextarea.value).trim();
    if (!textContent) {
      alert("Please upload a file (.txt, .csv) or paste Twi sentences into the text box first!");
      return;
    }

    const vocabSize = parseInt(vocabSizeInput.value, 10) || 500;

    trainModelBtn.disabled = true;
    trainModelBtn.textContent = "⏳ Training in Progress...";
    trainingProgressBox.classList.remove("hidden");
    trainResultsBox.classList.add("hidden");

    try {
      const resp = await fetch("/api/v1/upload-train", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          content: textContent,
          filename: uploadedFileName || "raw_pasted_corpus.txt",
          vocab_size: vocabSize,
        }),
      });

      const data = await resp.json();
      if (resp.ok && data.status === "success") {
        resTrainTime.textContent = `${data.training_time_ms} ms`;
        resSentCount.textContent = Number(data.num_sentences).toLocaleString();
        resVocabCount.textContent = Number(data.vocab_size).toLocaleString();
        resMergeCount.textContent = Number(data.num_merges).toLocaleString();
        resSampleInput.textContent = data.sample_input || "";

        resSampleTokens.innerHTML = "";
        (data.sample_tokens || []).forEach((t, i) => {
          const chip = document.createElement("div");
          chip.className = "token-chip cat-twi";
          chip.innerHTML = `<span class="token-text">${escapeHtml(t)}</span><span class="token-idx">#${i + 1}</span>`;
          resSampleTokens.appendChild(chip);
        });

        trainResultsBox.classList.remove("hidden");
        // Automatically switch active engine to BPE and re-tokenize current input
        const bpeRadio = document.querySelector('input[name="engine"][value="bpe"]');
        if (bpeRadio) {
          bpeRadio.checked = true;
          pillBpe.classList.add("active");
          pillRule.classList.remove("active");
        }
        triggerTokenize();
      } else {
        alert("Training error: " + (data.error || "Failed to train model."));
      }
    } catch (e) {
      console.error("Training request failed:", e);
      alert("Could not connect to training server. Please ensure the backend server is running.");
    } finally {
      trainModelBtn.disabled = false;
      trainModelBtn.textContent = "Train Subword Tokenizer Model";
      trainingProgressBox.classList.add("hidden");
    }
  });

  // Ensure system is in permanent pure Light Theme
  document.documentElement.removeAttribute("data-theme");
  localStorage.removeItem("twi_theme");

  // Initial loads
  triggerTokenize();
  loadCorpus();
  runEvalBtn.click();
});


