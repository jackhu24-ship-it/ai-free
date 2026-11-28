use crate::{TelemetryFrame, TelemetryHub};
use axum::{
    extract::State,
    http::{header, StatusCode},
    response::{
        sse::{Event, KeepAlive, Sse},
        Html, IntoResponse, Response,
    },
    routing::get,
    Json, Router,
};
use futures::stream::{self, Stream};
use std::{convert::Infallible, sync::Arc, time::Duration};
use tokio_stream::{wrappers::BroadcastStream, StreamExt};
use tower_http::cors::{Any, CorsLayer};

const DASHBOARD_HTML: &str = r#"<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>PHANToM Grid // MULTI-GPU VRAM GUARD</title>
  <style>
    body { background: #070B14; color: #F8FAFC; font-family: monospace; padding: 20px; }
    canvas { width: 100%; height: 320px; background: #0F172A; border: 1px solid #1E293B; }
  </style>
</head>
<body>
  <h2>PHANToM Grid // MULTI-GPU VRAM GUARD</h2>
  <div id="metrics">Connecting to http://127.0.0.1:9090/telemetry/stream ...</div>
  <canvas id="vram-canvas"></canvas>
  <script>
    const es = new EventSource("/telemetry/stream");
    es.onmessage = (e) => {
      if (e.data && e.data !== "keep-alive") {
        const d = JSON.parse(e.data);
        document.getElementById("metrics").textContent =
          `Module: ${d.module_id} | GPUs: ${d.gpu_count}x | Cluster VRAM: ${d.vram_used_mb} MB / ${d.vram_limit_mb} MB | Hottest GPU #${d.hottest_gpu_index}: ${d.max_single_gpu_vram_mb} MB`;
      }
    };
  </script>
</body>
</html>
"#;

pub fn create_telemetry_router(hub: Arc<TelemetryHub>) -> Router {
    let cors = CorsLayer::new()
        .allow_origin(Any)
        .allow_methods(Any)
        .allow_headers(Any);

    Router::new()
        .route("/", get(dashboard_index_handler))
        .route("/telemetry/stream", get(sse_telemetry_handler))
        .route("/telemetry/history", get(history_snapshot_handler))
        .layer(cors)
        .with_state(hub)
}

async fn dashboard_index_handler() -> Response {
    (
        StatusCode::OK,
        [(header::CONTENT_TYPE, "text/html; charset=utf-8")],
        Html(DASHBOARD_HTML),
    )
        .into_response()
}

async fn sse_telemetry_handler(
    State(hub): State<Arc<TelemetryHub>>,
) -> Sse<impl Stream<Item = Result<Event, Infallible>>> {
    let history_frames: Vec<TelemetryFrame> = hub
        .ring_buffer
        .read()
        .map(|buf| buf.iter().cloned().collect())
        .unwrap_or_default();

    let history_stream = stream::iter(history_frames).map(|frame| {
        let json = serde_json::to_string(&frame).unwrap_or_default();
        Ok(Event::default().data(json))
    });

    let rx = hub.tx.subscribe();
    let live_stream = BroadcastStream::new(rx).filter_map(|msg| match msg {
        Ok(frame) => {
            let json = serde_json::to_string(&frame).ok()?;
            Some(Ok(Event::default().data(json)))
        }
        Err(_) => None,
    });

    Sse::new(history_stream.chain(live_stream)).keep_alive(
        KeepAlive::new()
            .interval(Duration::from_secs(5))
            .text("keep-alive"),
    )
}

async fn history_snapshot_handler(
    State(hub): State<Arc<TelemetryHub>>,
) -> Json<Vec<TelemetryFrame>> {
    let history_frames: Vec<TelemetryFrame> = hub
        .ring_buffer
        .read()
        .map(|buf| buf.iter().cloned().collect())
        .unwrap_or_default();
    Json(history_frames)
}
