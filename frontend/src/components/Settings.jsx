import { useState } from 'react';
import './Settings.css';

export default function Settings({
  isOpen,
  onClose,
  onSaved,
  requireSetup = false,
}) {
  const [apiKey, setApiKey] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState('');

  if (!isOpen) {
    return null;
  }

  const handleSave = async () => {
    if (!apiKey.trim()) {
      setError('Please enter your OpenRouter API key.');
      return;
    }

    setIsSaving(true);
    setError('');

    try {
      await onSaved(apiKey.trim());
      setApiKey('');
      if (!requireSetup) {
        onClose();
      }
    } catch (err) {
      setError(err.message || 'Failed to save settings.');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="settings-overlay" onClick={requireSetup ? undefined : onClose}>
      <div
        className="settings-modal"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="settings-header">
          <h2>{requireSetup ? 'Welcome to LLM Council' : 'Settings'}</h2>
          {!requireSetup && (
            <button className="settings-close-btn" onClick={onClose} type="button">
              ×
            </button>
          )}
        </div>

        <p className="settings-description">
          {requireSetup
            ? 'Add your OpenRouter API key to start chatting with the council.'
            : 'Manage your OpenRouter API key for this device.'}
        </p>

        <label className="settings-label" htmlFor="api-key-input">
          OpenRouter API Key
        </label>
        <input
          id="api-key-input"
          className="settings-input"
          type="password"
          placeholder="sk-or-v1-..."
          value={apiKey}
          onChange={(event) => setApiKey(event.target.value)}
          autoFocus
        />

        <p className="settings-help">
          Get a key at{' '}
          <a
            href="https://openrouter.ai/keys"
            target="_blank"
            rel="noreferrer"
          >
            openrouter.ai/keys
          </a>
          . Your key is stored locally on this device.
        </p>

        {error && <p className="settings-error">{error}</p>}

        <div className="settings-actions">
          <button
            className="settings-save-btn"
            onClick={handleSave}
            disabled={isSaving}
            type="button"
          >
            {isSaving ? 'Saving...' : 'Save API Key'}
          </button>
        </div>
      </div>
    </div>
  );
}
