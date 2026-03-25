with open('C:/Users/Rajat Kumar/Downloads/interview-agent.jsx', 'r', encoding='utf-8') as f:
    jsx = f.read()

# ── 1. Update KEYS to include candidate ──
jsx = jsx.replace(
    '''const KEYS = {
  questions: "voxhire:questions",
  history: "voxhire:history",
  config: "voxhire:config",
  prompt: "voxhire:system-prompt",
  transcript: (id) => `voxhire:transcript:${id}`,
};''',
    '''const KEYS = {
  questions: "voxhire:questions",
  history: "voxhire:history",
  config: "voxhire:config",
  prompt: "voxhire:system-prompt",
  candidate: "voxhire:candidate",
  transcript: (id) => `voxhire:transcript:${id}`,
};

const DEFAULT_CANDIDATE = {
  name: "",
  role: "Software Engineer",
  company: "",
  interviewType: "General",
};'''
)

# ── 2. Add candidateInfo state after apiCfg ──
jsx = jsx.replace(
    '  const [sysPrompt, setSysPrompt] = useState(DEFAULT_PROMPT);',
    '''  const [candidateInfo, setCandidateInfo] = useState(DEFAULT_CANDIDATE);
  const [sysPrompt, setSysPrompt] = useState(DEFAULT_PROMPT);'''
)

# ── 3. Load candidateInfo from storage ──
jsx = jsx.replace(
    '''        const [storedQ, storedH, storedC, storedP] = await Promise.all([
          STORE.get(KEYS.questions),
          STORE.get(KEYS.history),
          STORE.get(KEYS.config),
          STORE.get(KEYS.prompt),
        ]);
        if (storedQ && Array.isArray(storedQ) && storedQ.length > 0) setQuestions(storedQ);
        if (storedH && Array.isArray(storedH)) setHistory(storedH);
        if (storedC && typeof storedC === "object") setApiCfg(prev => ({ ...prev, ...storedC }));
        if (storedP && typeof storedP === "string") setSysPrompt(storedP);''',
    '''        const [storedQ, storedH, storedC, storedP, storedCand] = await Promise.all([
          STORE.get(KEYS.questions),
          STORE.get(KEYS.history),
          STORE.get(KEYS.config),
          STORE.get(KEYS.prompt),
          STORE.get(KEYS.candidate),
        ]);
        if (storedQ && Array.isArray(storedQ) && storedQ.length > 0) setQuestions(storedQ);
        if (storedH && Array.isArray(storedH)) setHistory(storedH);
        if (storedC && typeof storedC === "object") setApiCfg(prev => ({ ...prev, ...storedC }));
        if (storedP && typeof storedP === "string") setSysPrompt(storedP);
        if (storedCand && typeof storedCand === "object") setCandidateInfo(prev => ({ ...prev, ...storedCand }));'''
)

# ── 4. Auto-save candidateInfo (after cfgLoaded effect) ──
jsx = jsx.replace(
    '''  // ─── Auto-save history whenever it changes ───''',
    '''  // ─── Auto-save candidate info when it changes ───
  const candLoaded = useRef(false);
  useEffect(() => {
    if (loading) return;
    if (!candLoaded.current) { candLoaded.current = true; return; }
    const t = setTimeout(() => { STORE.set(KEYS.candidate, candidateInfo); flash("Candidate saved"); }, 500);
    return () => clearTimeout(t);
  }, [candidateInfo, loading]);

  // ─── Auto-save history whenever it changes ───'''
)

# ── 5. Update doStart to pass candidate name/role ──
jsx = jsx.replace(
    '''        body: JSON.stringify({
          candidate_name: "Candidate",
          position: "Software Engineer",
          questions: questions.map(q => ({''',
    '''        body: JSON.stringify({
          candidate_name: candidateInfo.name || "Candidate",
          position: candidateInfo.role || "Software Engineer",
          questions: questions.map(q => ({'''
)

# ── 6. Update doEnd to use actual candidate name ──
jsx = jsx.replace(
    '      const entry = { id: sessionId, date: new Date().toISOString().split("T")[0], name: "Demo Candidate", dur, score, st: "done", msgCount: msgs.length };',
    '      const entry = { id: sessionId, date: new Date().toISOString().split("T")[0], name: candidateInfo.name || "Candidate", role: candidateInfo.role || "", dur, score, st: "done", msgCount: msgs.length };'
)

# ── 7. Update doStart dependencies ──
jsx = jsx.replace(
    '  }, [addMsg, questions, apiCfg, playAudio]);',
    '  }, [addMsg, questions, apiCfg, playAudio, candidateInfo]);'
)

# ── 8. Replace the admin tab with new version including Candidate Details ──
OLD_ADMIN = '''        {/* ──── ADMIN TAB ──── */}
        {tab === "admin" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 300px", gap: 14, minHeight: "calc(100vh - 95px)" }}>
            <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 16, overflow: "auto" }}>
              <h2 style={{ fontSize: 14, fontWeight: 700, marginBottom: 14 }}>Interview Questions <span style={{ fontSize: 11, fontWeight: 400, color: C.txtM }}>({questions.length})</span></h2>
              {questions.map((q, i) => <QCard key={q.id} q={q} idx={i} onUpdate={(id, d) => setQuestions(p => p.map(x => x.id === id ? { ...x, ...d } : x))} onDelete={id => setQuestions(p => p.filter(x => x.id !== id))} />)}
              <div style={{ background: C.bg, border: `2px dashed ${C.border}`, borderRadius: 9, padding: 14, marginTop: 10 }}>
                <h4 style={{ fontSize: 11.5, fontWeight: 600, marginBottom: 8, color: C.accentSoft }}>+ Add Question</h4>
                <input value={newQ.category} onChange={e => setNewQ(p => ({ ...p, category: e.target.value }))} placeholder="Category" style={{ ...fieldS, marginBottom: 7 }} />
                <textarea value={newQ.question} onChange={e => setNewQ(p => ({ ...p, question: e.target.value }))} placeholder="Question..." rows={2} style={{ ...fieldS, marginBottom: 7 }} />
                <textarea value={newQ.expectedPoints} onChange={e => setNewQ(p => ({ ...p, expectedPoints: e.target.value }))} placeholder="Expected points..." rows={2} style={{ ...fieldS, marginBottom: 7 }} />
                <button onClick={() => { if (!newQ.question.trim()) return; setQuestions(p => [...p, { id: Date.now(), ...newQ }]); setNewQ({ question: "", expectedPoints: "", category: "General" }); }} style={btnS(`linear-gradient(135deg,${C.accent},${C.accentSoft})`, C.accentGlow)}>Add</button>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 14 }}>
                <h3 style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 12 }}>🔑 API Keys</h3>
                {[{ l: "Groq Key", k: "groqKey", t: "password", p: "gsk_..." }, { l: "Sarvam Key", k: "sarvamKey", t: "password", p: "sv_..." }, { l: "Model", k: "model", t: "text", p: "llama-3.3-70b" }, { l: "Voice", k: "voice", t: "text", p: "priya" }, { l: "Language", k: "language", t: "text", p: "en-IN" }].map(f => (
                  <div key={f.k} style={{ marginBottom: 8 }}>
                    <label style={{ fontSize: 10, color: C.txtM, fontWeight: 600, display: "block", marginBottom: 2 }}>{f.l}</label>
                    <input type={f.t} value={apiCfg[f.k]} onChange={e => setApiCfg(p => ({ ...p, [f.k]: e.target.value }))} placeholder={f.p} style={{ ...fieldS, fontFamily: "'JetBrains Mono',monospace" }} />
                  </div>
                ))}
              </div>
              <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 14, flex: 1 }}>
                <h3 style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 8 }}>🧠 System Prompt</h3>
                <textarea value={sysPrompt} onChange={e => {
                  setSysPrompt(e.target.value);
                  // debounce save handled below
                }} rows={10} style={{ ...fieldS, fontFamily: "'JetBrains Mono',monospace", lineHeight: 1.5 }} />
              </div>

              {/* Data Management */}
              <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 14 }}>
                <h3 style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 10 }}>💾 Data Storage</h3>
                <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                    <span>Questions</span><span style={{ color: C.green }}>{questions.length} saved</span>
                  </div>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                    <span>Interviews</span><span style={{ color: C.green }}>{history.length} stored</span>
                  </div>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                    <span>API Config</span><span style={{ color: apiCfg.groqKey ? C.green : C.amber }}>{apiCfg.groqKey ? "Configured" : "Not set"}</span>
                  </div>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                    <span>System Prompt</span><span style={{ color: C.green }}>{sysPrompt.length} chars</span>
                  </div>
                  <div style={{ borderTop: `1px solid ${C.border}`, paddingTop: 8, marginTop: 4, display: "flex", gap: 6 }}>
                    <button onClick={() => { setQuestions(DEFAULT_QUESTIONS); flash("Questions reset"); }} style={{ ...btnS(`${C.amber}15`, "transparent", C.amber), fontSize: 10, flex: 1 }}>↺ Reset Questions</button>
                    <button onClick={() => { if (confirm("Delete ALL data including history and transcripts?")) clearAllData(); }} style={{ ...btnS(`${C.red}15`, "transparent", C.red), fontSize: 10, flex: 1 }}>🗑 Clear All</button>
                  </div>
                  <p style={{ fontSize: 9.5, color: C.txtD, marginTop: 4 }}>All data persists across sessions via built-in memory. Transcripts are stored per-interview and viewable in the History tab.</p>
                </div>
              </div>
            </div>
          </div>
        )}'''

NEW_ADMIN = '''        {/* ──── ADMIN TAB ──── */}
        {tab === "admin" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 14, minHeight: "calc(100vh - 95px)" }}>

            {/* ── Step 1: Candidate Details (full-width) ── */}
            <div style={{ background: C.surface, border: `1px solid ${C.accent}40`, borderRadius: 12, padding: 18, position: "relative", overflow: "hidden" }}>
              <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 3, background: `linear-gradient(90deg,${C.accent},${C.green})`, borderRadius: "12px 12px 0 0" }} />
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 16 }}>
                <div>
                  <h2 style={{ fontSize: 14, fontWeight: 700, marginBottom: 3 }}>
                    <span style={{ color: C.accentSoft }}>Step 1</span> — Candidate Details
                  </h2>
                  <p style={{ fontSize: 11, color: C.txtM }}>Fill this before starting the interview so the AI can greet the candidate by name and tailor the conversation.</p>
                </div>
                {candidateInfo.name && (
                  <div style={{ background: `${C.green}15`, border: `1px solid ${C.green}30`, borderRadius: 10, padding: "6px 12px", display: "flex", alignItems: "center", gap: 6, flexShrink: 0 }}>
                    <div style={{ width: 7, height: 7, borderRadius: "50%", background: C.green, animation: "blink 2s ease infinite" }} />
                    <span style={{ fontSize: 10.5, color: C.green, fontWeight: 600 }}>Ready to interview</span>
                  </div>
                )}
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr 1fr", gap: 12 }}>
                <div>
                  <label style={{ fontSize: 10, color: C.txtM, fontWeight: 600, display: "block", marginBottom: 4, textTransform: "uppercase", letterSpacing: .5 }}>
                    👤 Candidate Name <span style={{ color: C.red }}>*</span>
                  </label>
                  <input
                    value={candidateInfo.name}
                    onChange={e => setCandidateInfo(p => ({ ...p, name: e.target.value }))}
                    placeholder="e.g. Priya Sharma"
                    style={{ ...fieldS, fontSize: 13, padding: "9px 12px", borderColor: !candidateInfo.name ? `${C.amber}60` : C.borderLit }}
                  />
                  {!candidateInfo.name && <p style={{ fontSize: 9.5, color: C.amber, marginTop: 3 }}>⚠ Required for personalized greeting</p>}
                </div>
                <div>
                  <label style={{ fontSize: 10, color: C.txtM, fontWeight: 600, display: "block", marginBottom: 4, textTransform: "uppercase", letterSpacing: .5 }}>
                    💼 Role / Position <span style={{ color: C.red }}>*</span>
                  </label>
                  <input
                    value={candidateInfo.role}
                    onChange={e => setCandidateInfo(p => ({ ...p, role: e.target.value }))}
                    placeholder="e.g. Senior Frontend Developer"
                    style={{ ...fieldS, fontSize: 13, padding: "9px 12px" }}
                  />
                </div>
                <div>
                  <label style={{ fontSize: 10, color: C.txtM, fontWeight: 600, display: "block", marginBottom: 4, textTransform: "uppercase", letterSpacing: .5 }}>
                    🏢 Current Company
                  </label>
                  <input
                    value={candidateInfo.company}
                    onChange={e => setCandidateInfo(p => ({ ...p, company: e.target.value }))}
                    placeholder="e.g. Infosys (optional)"
                    style={{ ...fieldS, fontSize: 13, padding: "9px 12px" }}
                  />
                </div>
                <div>
                  <label style={{ fontSize: 10, color: C.txtM, fontWeight: 600, display: "block", marginBottom: 4, textTransform: "uppercase", letterSpacing: .5 }}>
                    🎯 Interview Type
                  </label>
                  <select
                    value={candidateInfo.interviewType}
                    onChange={e => setCandidateInfo(p => ({ ...p, interviewType: e.target.value }))}
                    style={{ ...fieldS, fontSize: 13, padding: "9px 12px", cursor: "pointer" }}
                  >
                    {["General", "Technical", "HR", "Behavioral", "Leadership", "Case Study"].map(t => (
                      <option key={t} value={t} style={{ background: C.bg }}>{t}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Preview card */}
              {candidateInfo.name && (
                <div style={{ marginTop: 14, background: C.bg, border: `1px solid ${C.border}`, borderRadius: 9, padding: "11px 14px", display: "flex", alignItems: "center", gap: 12 }}>
                  <div style={{ width: 40, height: 40, borderRadius: "50%", background: `linear-gradient(135deg,${C.accent},${C.green})`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 18, flexShrink: 0 }}>👤</div>
                  <div style={{ flex: 1 }}>
                    <p style={{ fontSize: 13, fontWeight: 600, color: C.txt, marginBottom: 2 }}>{candidateInfo.name}</p>
                    <p style={{ fontSize: 11, color: C.txtM }}>
                      {candidateInfo.role}
                      {candidateInfo.company && <span> · {candidateInfo.company}</span>}
                      <span style={{ marginLeft: 8, background: `${C.accent}20`, color: C.accentSoft, padding: "1px 7px", borderRadius: 8, fontSize: 10 }}>{candidateInfo.interviewType}</span>
                    </p>
                  </div>
                  <div style={{ fontSize: 11, color: C.txtD, textAlign: "right" }}>
                    <p>AI will greet as:</p>
                    <p style={{ color: C.accentSoft, fontStyle: "italic", marginTop: 2 }}>"Hello {candidateInfo.name}, welcome!"</p>
                  </div>
                </div>
              )}
            </div>

            {/* ── Step 2: Questions + Settings ── */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 300px", gap: 14 }}>
              {/* Questions */}
              <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 16, overflow: "auto" }}>
                <h2 style={{ fontSize: 14, fontWeight: 700, marginBottom: 4 }}>
                  <span style={{ color: C.accentSoft }}>Step 2</span> — Interview Questions <span style={{ fontSize: 11, fontWeight: 400, color: C.txtM }}>({questions.length})</span>
                </h2>
                <p style={{ fontSize: 11, color: C.txtM, marginBottom: 14 }}>Add or edit questions the AI will ask. Each question can have expected answer points for scoring.</p>
                {questions.map((q, i) => <QCard key={q.id} q={q} idx={i} onUpdate={(id, d) => setQuestions(p => p.map(x => x.id === id ? { ...x, ...d } : x))} onDelete={id => setQuestions(p => p.filter(x => x.id !== id))} />)}
                <div style={{ background: C.bg, border: `2px dashed ${C.border}`, borderRadius: 9, padding: 14, marginTop: 10 }}>
                  <h4 style={{ fontSize: 11.5, fontWeight: 600, marginBottom: 8, color: C.accentSoft }}>+ Add Question</h4>
                  <input value={newQ.category} onChange={e => setNewQ(p => ({ ...p, category: e.target.value }))} placeholder="Category" style={{ ...fieldS, marginBottom: 7 }} />
                  <textarea value={newQ.question} onChange={e => setNewQ(p => ({ ...p, question: e.target.value }))} placeholder="Question..." rows={2} style={{ ...fieldS, marginBottom: 7 }} />
                  <textarea value={newQ.expectedPoints} onChange={e => setNewQ(p => ({ ...p, expectedPoints: e.target.value }))} placeholder="Expected points..." rows={2} style={{ ...fieldS, marginBottom: 7 }} />
                  <button onClick={() => { if (!newQ.question.trim()) return; setQuestions(p => [...p, { id: Date.now(), ...newQ }]); setNewQ({ question: "", expectedPoints: "", category: "General" }); }} style={btnS(`linear-gradient(135deg,${C.accent},${C.accentSoft})`, C.accentGlow)}>Add</button>
                </div>
              </div>

              {/* Right: API + Prompt + Storage */}
              <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 14 }}>
                  <h3 style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 12 }}>🔑 API Keys</h3>
                  {[{ l: "Groq Key", k: "groqKey", t: "password", p: "gsk_..." }, { l: "Sarvam Key", k: "sarvamKey", t: "password", p: "sv_..." }, { l: "Model", k: "model", t: "text", p: "llama-3.3-70b" }, { l: "Voice", k: "voice", t: "text", p: "priya" }, { l: "Language", k: "language", t: "text", p: "en-IN" }].map(f => (
                    <div key={f.k} style={{ marginBottom: 8 }}>
                      <label style={{ fontSize: 10, color: C.txtM, fontWeight: 600, display: "block", marginBottom: 2 }}>{f.l}</label>
                      <input type={f.t} value={apiCfg[f.k]} onChange={e => setApiCfg(p => ({ ...p, [f.k]: e.target.value }))} placeholder={f.p} style={{ ...fieldS, fontFamily: "'JetBrains Mono',monospace" }} />
                    </div>
                  ))}
                </div>
                <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 14, flex: 1 }}>
                  <h3 style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 8 }}>🧠 System Prompt</h3>
                  <textarea value={sysPrompt} onChange={e => setSysPrompt(e.target.value)} rows={10} style={{ ...fieldS, fontFamily: "'JetBrains Mono',monospace", lineHeight: 1.5 }} />
                </div>
                <div style={{ background: C.surface, border: `1px solid ${C.border}`, borderRadius: 12, padding: 14 }}>
                  <h3 style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 10 }}>💾 Data Storage</h3>
                  <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                      <span>Candidate</span><span style={{ color: candidateInfo.name ? C.green : C.amber }}>{candidateInfo.name || "Not set"}</span>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                      <span>Questions</span><span style={{ color: C.green }}>{questions.length} saved</span>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                      <span>Interviews</span><span style={{ color: C.green }}>{history.length} stored</span>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, color: C.txtM }}>
                      <span>System Prompt</span><span style={{ color: C.green }}>{sysPrompt.length} chars</span>
                    </div>
                    <div style={{ borderTop: `1px solid ${C.border}`, paddingTop: 8, marginTop: 4, display: "flex", gap: 6 }}>
                      <button onClick={() => { setQuestions(DEFAULT_QUESTIONS); flash("Questions reset"); }} style={{ ...btnS(`${C.amber}15`, "transparent", C.amber), fontSize: 10, flex: 1 }}>↺ Reset Qs</button>
                      <button onClick={() => { if (confirm("Delete ALL data including history and transcripts?")) clearAllData(); }} style={{ ...btnS(`${C.red}15`, "transparent", C.red), fontSize: 10, flex: 1 }}>🗑 Clear All</button>
                    </div>
                    <p style={{ fontSize: 9.5, color: C.txtD, marginTop: 4 }}>All data persists across sessions. Transcripts viewable in History tab.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}'''

assert OLD_ADMIN in jsx, "Admin tab block not found!"
jsx = jsx.replace(OLD_ADMIN, NEW_ADMIN)

# ── 9. Update interview idle screen to show candidate info ──
OLD_IDLE = '''                <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 18, padding: 30 }}>
                  <Orb phase="idle" onClick={doStart} size={100} />
                  <div style={{ textAlign: "center", marginTop: 14 }}>
                    <h3 style={{ fontSize: 17, fontWeight: 600, marginBottom: 5 }}>Ready to Interview</h3>
                    <p style={{ color: C.txtM, fontSize: 12, maxWidth: 360, lineHeight: 1.5 }}>
                      Click the orb or press Start. The AI will greet the candidate first, then you control the mic — tap to record, tap again to stop. Simple.
                    </p>
                  </div>
                  <div style={{ display: "flex", gap: 16, marginTop: 10, fontSize: 11, color: C.txtD }}>
                    <span>🎙 Tap = Record</span><span>⏹ Tap = Stop</span><span>❚❚ Pause anytime</span>
                  </div>
                </div>'''

NEW_IDLE = '''                <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 18, padding: 30 }}>
                  <Orb phase="idle" onClick={doStart} size={100} />
                  <div style={{ textAlign: "center", marginTop: 14 }}>
                    {candidateInfo.name ? (
                      <>
                        <h3 style={{ fontSize: 17, fontWeight: 600, marginBottom: 6 }}>
                          Ready to Interview <span style={{ color: C.accent }}>{candidateInfo.name}</span>
                        </h3>
                        <div style={{ display: "inline-flex", alignItems: "center", gap: 8, background: `${C.accent}12`, border: `1px solid ${C.accent}25`, borderRadius: 20, padding: "5px 14px", marginBottom: 8 }}>
                          <span style={{ fontSize: 11, color: C.accentSoft }}>💼 {candidateInfo.role}</span>
                          {candidateInfo.company && <><span style={{ color: C.txtD }}>·</span><span style={{ fontSize: 11, color: C.txtM }}>{candidateInfo.company}</span></>}
                          <span style={{ fontSize: 10, background: `${C.green}20`, color: C.green, padding: "1px 7px", borderRadius: 8 }}>{candidateInfo.interviewType}</span>
                        </div>
                        <p style={{ color: C.txtM, fontSize: 12, maxWidth: 380, lineHeight: 1.5 }}>
                          The AI will greet <strong style={{ color: C.txt }}>{candidateInfo.name}</strong> by name and conduct a {candidateInfo.interviewType.toLowerCase()} interview for the <strong style={{ color: C.txt }}>{candidateInfo.role}</strong> role.
                        </p>
                      </>
                    ) : (
                      <>
                        <h3 style={{ fontSize: 17, fontWeight: 600, marginBottom: 5 }}>Ready to Interview</h3>
                        <div style={{ background: `${C.amber}12`, border: `1px solid ${C.amber}30`, borderRadius: 9, padding: "8px 14px", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                          <span style={{ fontSize: 13 }}>⚠️</span>
                          <p style={{ color: C.amber, fontSize: 11 }}>No candidate set — go to <strong>Admin</strong> to add candidate details for a personalized interview.</p>
                        </div>
                        <p style={{ color: C.txtM, fontSize: 12, maxWidth: 360, lineHeight: 1.5 }}>
                          Click the orb or press Start to begin a generic interview session.
                        </p>
                      </>
                    )}
                  </div>
                  <div style={{ display: "flex", gap: 16, marginTop: 6, fontSize: 11, color: C.txtD }}>
                    <span>🎙 Tap = Record</span><span>⏹ Tap = Stop</span><span>❚❚ Pause anytime</span>
                  </div>
                </div>'''

assert OLD_IDLE in jsx, "Idle screen not found!"
jsx = jsx.replace(OLD_IDLE, NEW_IDLE)

# ── 10. Update history table to show Role column ──
jsx = jsx.replace(
    '                    <div style={{ display: "grid", gridTemplateColumns: ".9fr 1.4fr .6fr .6fr .6fr .8fr", padding: "7px 12px", background: C.bg, fontSize: 9.5, fontWeight: 600, color: C.txtD, textTransform: "uppercase", letterSpacing: .5 }}>\n                    <span>Date</span><span>Candidate</span><span>Duration</span><span>Score</span><span>Msgs</span><span>Actions</span>',
    '                    <div style={{ display: "grid", gridTemplateColumns: ".8fr 1.1fr .9fr .6fr .6fr .6fr .8fr", padding: "7px 12px", background: C.bg, fontSize: 9.5, fontWeight: 600, color: C.txtD, textTransform: "uppercase", letterSpacing: .5 }}>\n                    <span>Date</span><span>Candidate</span><span>Role</span><span>Duration</span><span>Score</span><span>Msgs</span><span>Actions</span>'
)
jsx = jsx.replace(
    '                    <div key={h.id} style={{ display: "grid", gridTemplateColumns: ".9fr 1.4fr .6fr .6fr .6fr .8fr"',
    '                    <div key={h.id} style={{ display: "grid", gridTemplateColumns: ".8fr 1.1fr .9fr .6fr .6fr .6fr .8fr"'
)
jsx = jsx.replace(
    '                      <span style={{ color: C.txtM }}>{h.date}</span>\n                      <span style={{ fontWeight: 500 }}>{h.name}</span>\n                      <span style={{ color: C.txtM }}>{h.dur}</span>',
    '                      <span style={{ color: C.txtM }}>{h.date}</span>\n                      <span style={{ fontWeight: 500 }}>{h.name}</span>\n                      <span style={{ color: C.txtM, fontSize: 11 }}>{h.role || "—"}</span>\n                      <span style={{ color: C.txtM }}>{h.dur}</span>'
)

with open('C:/Users/Rajat Kumar/Downloads/interview-agent.jsx', 'w', encoding='utf-8') as f:
    f.write(jsx)

print("JSX patched successfully")
print("candidateInfo state:", "candidateInfo" in jsx)
print("Admin card:", "Step 1" in jsx)
print("Idle preview:", "Ready to Interview" in jsx)
