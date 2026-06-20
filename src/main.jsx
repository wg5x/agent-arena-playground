import React, { useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API_BASE = "http://127.0.0.1:8000";
const ROOM_ID = "demo";

async function request(path, options) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    throw new Error(`API ${response.status}: ${path}`);
  }
  return response.json();
}

function Avatar({ agent }) {
  return (
    <div className="avatar" style={{ background: agent?.color || "#64748b" }}>
      {agent?.avatar || "?"}
    </div>
  );
}

function Tag({ children, hot }) {
  return <span className={`tag${hot ? " hot" : ""}`}>{children}</span>;
}

function Sidebar({ room }) {
  const stateMap = useMemo(() => {
    return Object.fromEntries((room?.agentStates || []).map((item) => [item.name, item.state]));
  }, [room]);

  return (
    <aside className="sidebar">
      <header className="workspace-head">
        <div className="brand-mark">斗</div>
        <div>
          <b>Agent Arena</b>
          <span>凡人只读会议室</span>
        </div>
      </header>

      <nav className="channel-list" aria-label="会议室导航">
        <section className="group">
          <h3>Rooms</h3>
          <div className="channel active">
            <span># 奶茶团购拷打局</span>
            <small>{room?.round ?? "-"}</small>
          </div>
          <div className="channel">
            <span># AI 产品定价</span>
            <small>3</small>
          </div>
          <div className="channel">
            <span># 短视频选题会</span>
            <small>9</small>
          </div>
        </section>

        <section className="group">
          <h3>Agents</h3>
          <div className="channel">
            <span>会议室管理 Agent</span>
            <small>{stateMap["会议室管理 Agent"] || "控场"}</small>
          </div>
          <div className="channel">
            <span>冷脸财务预测师</span>
            <small>{stateMap["财务预测师"] || "旁听"}</small>
          </div>
          <div className="channel">
            <span>毒舌增长顾问</span>
            <small>{stateMap["增长顾问"] || "旁听"}</small>
          </div>
          <div className="channel">
            <span>县城奶茶店老板</span>
            <small>{stateMap["县城奶茶店老板"] || "旁听"}</small>
          </div>
          <div className="channel">
            <span>小红书种草女王</span>
            <small>{stateMap["小红书种草女王"] || "旁听"}</small>
          </div>
          <div className="channel">
            <span>甲方采购</span>
            <small>{stateMap["甲方采购"] || "候场"}</small>
          </div>
        </section>

        <section className="group">
          <h3>Clips</h3>
          <div className="channel">
            <span>最狠反驳</span>
            <small>1</small>
          </div>
          <div className="channel">
            <span>离谱假设</span>
            <small>2</small>
          </div>
          <div className="channel">
            <span>可剪短句</span>
            <small>{room?.savedHighlights ?? 0}</small>
          </div>
        </section>
      </nav>

      <footer className="viewer">
        <div className="avatar viewer-avatar">凡</div>
        <div>
          <b>凡人观众</b>
          <span>只能旁听和吐槽</span>
        </div>
      </footer>
    </aside>
  );
}

function Message({ message, agents, newest }) {
  if (message.kind === "note") {
    return <div className={`system-note${newest ? " newest" : ""}`}>{message.content}</div>;
  }

  const agent = agents?.[message.agentId];
  return (
    <article className={`message${newest ? " newest" : ""}`}>
      <Avatar agent={agent} />
      <div>
        <div className="meta">
          <b>{agent?.name || message.agentId}</b>
          <span>
            {message.time} · {message.state}
          </span>
          {message.heat ? <Tag hot>heat {message.heat}</Tag> : null}
        </div>
        <div className={`bubble${message.hot ? " hot" : ""}${message.manager ? " manager" : ""}`}>
          {message.content}
        </div>
        <div className="actions">
          {(message.tags || []).map((tag) => (
            <Tag key={tag}>{tag}</Tag>
          ))}
        </div>
      </div>
    </article>
  );
}

function Inspector({ room }) {
  return (
    <aside className="inspector">
      <header className="inspector-head">
        <h2>房间状态</h2>
        <Tag hot>{room?.status || "loading"}</Tag>
      </header>

      <div className="inspector-body">
        <section className="section">
          <h3>当前焦点</h3>
          <div className="focus-card">{room?.focus}</div>
        </section>

        <section className="section">
          <h3>冲突等级</h3>
          <div className="heat" aria-label="冲突等级">
            {[0, 1, 2, 3].map((index) => (
              <span key={index} className={index < (room?.heat || 0) ? "on" : ""} />
            ))}
          </div>
        </section>

        <Rows title="未验证假设" rows={room?.assumptions || []} valueKey="owner" />
        <Rows title="人物状态" rows={room?.agentStates || []} valueKey="state" />

        <section className="section">
          <h3>名场面候选</h3>
          <div className="focus-card" dangerouslySetInnerHTML={{ __html: room?.highlight || "" }} />
        </section>

        <section className="section">
          <h3>凡人翻译</h3>
          <div className="focus-card">{room?.translation}</div>
        </section>
      </div>
    </aside>
  );
}

function Rows({ title, rows, valueKey }) {
  return (
    <section className="section">
      <h3>{title}</h3>
      {rows.map((row) => (
        <div className="row" key={`${row.label || row.name}-${row[valueKey]}`}>
          <b>{row.label || row.name}</b>
          <span>{row[valueKey]}</span>
        </div>
      ))}
    </section>
  );
}

function App() {
  const [room, setRoom] = useState(null);
  const [messages, setMessages] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [newestId, setNewestId] = useState(null);
  const feedRef = useRef(null);
  const newestRef = useRef(null);

  async function loadRoom() {
    const [roomData, messageData] = await Promise.all([
      request(`/api/rooms/${ROOM_ID}`),
      request(`/api/rooms/${ROOM_ID}/messages`),
    ]);
    setRoom(roomData);
    setMessages(messageData);
    setNewestId(messageData.at(-1)?.id || null);
  }

  useEffect(() => {
    loadRoom().catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (!newestRef.current || !feedRef.current) return;
    const top = newestRef.current.offsetTop - Math.max(24, feedRef.current.clientHeight * 0.32);
    feedRef.current.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
  }, [newestId]);

  async function handleTick() {
    if (!room?.hasNext || busy) return;
    setBusy(true);
    setError("");
    try {
      const payload = await request(`/api/rooms/${ROOM_ID}/tick`, { method: "POST" });
      setRoom(payload.room);
      setMessages((current) => [...current, ...payload.newMessages]);
      setNewestId(payload.newMessages.at(-1)?.id || newestId);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleHighlight() {
    setBusy(true);
    setError("");
    try {
      const updated = await request(`/api/rooms/${ROOM_ID}/highlights`, { method: "POST" });
      setRoom(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleReset() {
    setBusy(true);
    setError("");
    try {
      const payload = await request(`/api/rooms/${ROOM_ID}/reset`, { method: "POST" });
      setRoom(payload.room);
      setMessages(payload.messages);
      setNewestId(payload.messages.at(-1)?.id || null);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function jumpLatest() {
    feedRef.current?.scrollTo({ top: feedRef.current.scrollHeight, behavior: "smooth" });
  }

  const nextText = room?.hasNext ? (busy ? "推进中" : "推进") : "演示结束";

  return (
    <div className="app">
      <Sidebar room={room} />
      <main className="main">
        <header className="topbar">
          <div className="title">
            <h1># {room?.title || "奶茶团购拷打局"}</h1>
            <p>
              主题：{room?.topic || "县城奶茶店要不要做抖音团购？"} · {room?.status || "-"} 后第{" "}
              {room?.round || "-"} 轮
            </p>
          </div>
          <div className="tabs" aria-label="视图切换">
            <button className="active">会议流</button>
            <button>名场面</button>
            <button>回放</button>
          </div>
          <div className="top-actions" aria-label="演示操作">
            <button className="ghost" onClick={jumpLatest}>
              回到最新
            </button>
            <button className="secondary compact" onClick={handleReset} disabled={busy}>
              重置
            </button>
            <button className="primary" onClick={handleTick} disabled={busy || !room?.hasNext}>
              {nextText}
            </button>
          </div>
        </header>

        {error ? <div className="error-bar">{error}</div> : null}

        <section className="feed" ref={feedRef} aria-live="polite">
          {messages.map((message) => (
            <div
              key={message.id}
              ref={message.id === newestId ? newestRef : null}
              className="message-anchor"
            >
              <Message message={message} agents={room?.agents} newest={message.id === newestId} />
            </div>
          ))}
        </section>

        <footer className="compose">
          <div className="tea-input">茶水间：凡人可以吐槽，但不会直接打断会议</div>
          <button className="ghost" onClick={jumpLatest}>
            回到最新
          </button>
          <button className="secondary" onClick={handleHighlight} disabled={busy}>
            标记当前句
          </button>
          <button className="primary" onClick={handleTick} disabled={busy || !room?.hasNext}>
            {room?.hasNext ? "单步推进" : "演示结束"}
          </button>
        </footer>
      </main>
      <Inspector room={room} />
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
