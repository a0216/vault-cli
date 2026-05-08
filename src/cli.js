#!/usr/bin/env node
'use strict';

const { Command } = require('commander');
const pkg = require('../package.json');
const initCmd = require('./commands/init');
const addCmd = require('./commands/add');
const getCmd = require('./commands/get');
const listCmd = require('./commands/list');
const deleteCmd = require('./commands/delete');
const statusCmd = require('./commands/status');

const program = new Command();

program
  .name('safekey')
  .description('🔐 极简本地密码保险箱')
  .version(pkg.version);

// init
program
  .command('init')
  .description('初始化保险箱（设置主密码）')
  .action(initCmd);

// add
program
  .command('add [name]')
  .description('添加一条记录（未提供 name 则交互输入）')
  .option('-n, --name <name>', '记录名称')
  .option('-v, --value <value>', '记录值（可选，留空则交互输入）')
  .action(addCmd);

// get
program
  .command('get [name]')
  .description('查询记录并复制到剪贴板')
  .option('-c, --copy', '复制到剪贴板（默认行为）', true)
  .option('--no-copy', '仅打印不复制')
  .action(getCmd);

// list
program
  .command('list')
  .alias('ls')
  .description('列出所有记录名称')
  .action(listCmd);

// delete
program
  .command('delete <name>')
  .alias('rm')
  .description('删除一条记录')
  .action(deleteCmd);

// status
program
  .command('status')
  .alias('st')
  .description('查看保险箱状态')
  .action(statusCmd);

program.parse(process.argv);

// 无参数时显示帮助
if (!process.argv.slice(2).length) {
  program.outputHelp();
}
