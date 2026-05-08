'use strict';

const { loadConfig, isInitialized, VAULT_DIR, DATA_FILE } = require('../core/vault');

module.exports = async function statusCmd() {
  if (!isInitialized()) {
    console.log('❌ 保险箱未初始化');
    console.log('💡 执行 safekey init 开始使用');
    return;
  }

  const config = loadConfig();
  console.log('🔐 safekey 状态');
  console.log(`  版本:       ${config?.version || '未知'}`);
  console.log(`  创建时间:   ${config?.createdAt || '未知'}`);
  console.log(`  数据目录:   ${VAULT_DIR}`);
  console.log(`  数据文件:   ${DATA_FILE}`);
  console.log(`  加密算法:   AES-256-GCM`);
};
