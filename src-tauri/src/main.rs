#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::sync::Mutex;
use std::time::Duration;

use reqwest::blocking::Client;
use tauri::{AppHandle, Manager, RunEvent};
use tauri_plugin_shell::process::CommandChild;
use tauri_plugin_shell::ShellExt;

struct SidecarState {
    child: Mutex<Option<CommandChild>>,
}

const API_URL: &str = "http://127.0.0.1:8001/health";
const HEALTH_TIMEOUT_SECS: u64 = 30;

fn wait_for_backend() -> Result<(), String> {
    let client = Client::builder()
        .timeout(Duration::from_secs(2))
        .build()
        .map_err(|error| error.to_string())?;

    let deadline = std::time::Instant::now() + Duration::from_secs(HEALTH_TIMEOUT_SECS);

    while std::time::Instant::now() < deadline {
        if let Ok(response) = client.get(API_URL).send() {
            if response.status().is_success() {
                return Ok(());
            }
        }
        std::thread::sleep(Duration::from_millis(200));
    }

    Err("Backend failed to start within 30 seconds.".to_string())
}

fn spawn_sidecar(app: &AppHandle) -> Result<CommandChild, String> {
    let sidecar_command = app
        .shell()
        .sidecar("llm-council-api")
        .map_err(|error| error.to_string())?;

    let (_rx, child) = sidecar_command
        .spawn()
        .map_err(|error| error.to_string())?;

    wait_for_backend()?;
    Ok(child)
}

fn kill_sidecar(app: &AppHandle) {
    if let Some(state) = app.try_state::<SidecarState>() {
        if let Ok(mut guard) = state.child.lock() {
            if let Some(child) = guard.take() {
                let _ = child.kill();
            }
        }
    }
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            if cfg!(debug_assertions) {
                return Ok(());
            }

            let child = spawn_sidecar(app.handle())?;
            app.manage(SidecarState {
                child: Mutex::new(Some(child)),
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building tauri application")
        .run(|app_handle, event| {
            if let RunEvent::Exit = event {
                kill_sidecar(app_handle);
            }
        });
}
