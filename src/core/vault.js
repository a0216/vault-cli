'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const os = require('os');

// ── 配置 ──────────────────────────────────────────────
const VAULT_DIR = path.join(os.homedir(), '.safekey-cli');
const DATA_FILE = path.join(VAULT_DIR, 'data.enc');
const CONFIG_FILE = path.join(VAULT_DIR, 'config.json');
const VAULT_HEADER = 'VAULT_V1:';

/**
 * 生成 AES256 密钥（从主密码 + salt）
 */
function deriveKey(masterPassword, salt) {
  return crypto.pbkdf2Sync(masterPassword, salt, 100_000, 32, 'sha256');
}

/**
 * AES256-GCM 加密
 */
function encrypt(plaintext, masterPassword) {
  const salt = crypto.randomBytes(16);
  const key = deriveKey(masterPassword, salt);
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv('aes-256-gcm', key, iv);

  let encrypted = cipher.update(plaintext, 'utf8', 'hex');
  encrypted += cipher.final('hex');
  const authTag = cipher.getAuthTag();

  // 格式: HEADER + base64(salt + iv + authTag + encrypted)
  const payload = Buffer.concat([salt, iv, authTag, Buffer.from(encrypted, 'hex')]);
  return VAULT_HEADER + payload.toString('base64');
}

/**
 * AES256-GCM 解密
 */
function decrypt(encryptedStr, masterPassword) {
  if (!encryptedStr.startsWith(VAULT_HEADER)) {
    throw new Error('数据格式无效，可能已损坏');
  }

  const payload = Buffer.from(encryptedStr.slice(VAULT_HEADER.length), 'base64');
  const salt = payload.subarray(0, 16);
  const iv = payload.subarray(16, 28);
  const authTag = payload.subarray(28, 44);
  const encrypted = payload.subarray(44).toString('hex');

  const key = deriveKey(masterPassword, salt);
  const decipher = crypto.createDecipheriv('aes-256-gcm', key, iv);
  decipher.setAuthTag(authTag);

  let decrypted = decipher.update(encrypted, 'hex', 'utf8');
  decrypted += decipher.final('utf8');
  return decrypted;
}

/**
 * 初始化目录
 */
function ensureDir() {
  if (!fs.existsSync(VAULT_DIR)) {
    fs.mkdirSync(VAULT_DIR, { mode: 0o700 });
  }
}

/**
 * 读取配置
 */
function loadConfig() {
  ensureDir();
  if (fs.existsSync(CONFIG_FILE)) {
    return JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'));
  }
  return null;
}

/**
 * 保存配置
 */
function saveConfig(config) {
  ensureDir();
  fs.writeFileSync(CONFIG_FILE, JSON.stringify(config, null, 2), { mode: 0o600 });
}

/**
 * 读取所有记录
 */
function loadData(masterPassword) {
  ensureDir();
  if (!fs.existsSync(DATA_FILE)) {
    return {};
  }
  const encrypted = fs.readFileSync(DATA_FILE, 'utf8');
  if (!encrypted.trim()) return {};
  const json = decrypt(encrypted, masterPassword);
  return JSON.parse(json);
}

/**
 * 保存所有记录
 */
function saveData(data, masterPassword) {
  ensureDir();
  const json = JSON.stringify(data, null, 2);
  const encrypted = encrypt(json, masterPassword);
  // 原子写入：先写临时文件再 rename
  const tmpFile = DATA_FILE + '.tmp';
  fs.writeFileSync(tmpFile, encrypted, { mode: 0o600 });
  fs.renameSync(tmpFile, DATA_FILE);
}

/**
 * 检查是否已初始化
 */
function isInitialized() {
  return fs.existsSync(DATA_FILE) && fs.existsSync(CONFIG_FILE);
}

module.exports = {
  loadConfig,
  saveConfig,
  loadData,
  saveData,
  isInitialized,
  VAULT_DIR,
  DATA_FILE,
};
