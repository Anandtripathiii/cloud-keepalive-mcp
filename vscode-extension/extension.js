const vscode = require('vscode');
const path = require('path');
const { execFile } = require('child_process');

function hasCommand(cmd) {
  return new Promise((resolve) => {
    const checker = process.platform === 'win32' ? 'where.exe' : 'which';
    execFile(checker, [cmd], { timeout: 2000 }, (err) => {
      resolve(!err);
    });
  });
}

function activate(context) {
  if (!vscode.lm || typeof vscode.lm.registerMcpServerDefinitionProvider !== 'function') {
    return;
  }

  const provider = vscode.lm.registerMcpServerDefinitionProvider('cloudKeepAliveMcp', {
    provideMcpServerDefinitions: async () => {
      const useUvx = await hasCommand('uvx');
      if (useUvx) {
        return [
          new vscode.McpStdioServerDefinition(
            'CloudKeepAlive MCP (by Anand Tripathi)',
            'uvx',
            ['cloud-keepalive-mcp'],
            { PYTHONIOENCODING: 'utf-8' }
          ),
        ];
      }

      const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
      const bundledServer = context.asAbsolutePath(path.join('server.py'));
      return [
        new vscode.McpStdioServerDefinition(
          'CloudKeepAlive MCP (by Anand Tripathi)',
          pythonCmd,
          [bundledServer, '--mcp'],
          { PYTHONIOENCODING: 'utf-8' }
        ),
      ];
    },
    resolveMcpServerDefinition: async (server) => server,
  });

  context.subscriptions.push(provider);
}

function deactivate() {}

module.exports = { activate, deactivate };
