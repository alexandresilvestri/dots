lvim.builtin.indentlines.options.use_treesitter = false
lvim.builtin.indentlines.options.use_treesitter_scope = false

-- Theme
vim.opt.termguicolors = false
lvim.colorscheme = "default"

require("lvim.lsp.manager").setup("ruff", {
  cmd = { "ruff", "server" },
})

vim.opt.expandtab = true
vim.opt.tabstop = 2
vim.opt.shiftwidth = 2
vim.opt.softtabstop = 2

-- Inline Gitblame
lvim.builtin.gitsigns.opts.current_line_blame = true
lvim.builtin.gitsigns.opts.current_line_blame_opts = {
  delay = 300,
  virt_text_pos = "eol", -- end of line
}
lvim.builtin.gitsigns.opts.current_line_blame_formatter =
  "  <author>, <author_time:%Y-%m-%d> · <summary>"

vim.diagnostic.config({
  virtual_text = { current_line = false },
  virtual_lines = { current_line = true },
})

local predicates_kept_from_nvim_builtin = { ["has-ancestor?"] = true, ["has-parent?"] = true }
local ts_query = require "vim.treesitter.query"
local original_add_predicate = ts_query.add_predicate
ts_query.add_predicate = function(name, handler, opts)
  if predicates_kept_from_nvim_builtin[name] then
    return
  end
  return original_add_predicate(name, handler, opts)
end

local dap = require("dap")

dap.adapters.codelldb = {
  type = "server",
  port = "${port}",
  executable = {
    -- This maps to the path where Mason installed CodeLLDB
    command = vim.fn.stdpath("data") .. "/mason/bin/codelldb",
    args = { "--port", "${port}" },
  }
}

dap.configurations.rust = {
  {
    name = "Launch Rust debugger",
    type = "codelldb",
    request = "launch",
    program = function()
      return vim.fn.input("Path to executable: ", vim.fn.getcwd() .. "/target/debug/", "file")
    end,
    cwd = "${workspaceFolder}",
    stopOnEntry = false,
  },
}


dap.adapters["pwa-node"] = {
  type = "server",
  host = "localhost",
  port = "${port}",
  executable = {
    command = vim.fn.stdpath("data") .. "/mason/bin/js-debug-adapter",
    args = { "${port}" },
  },
}

for _, lang in ipairs({ "typescript", "javascript" }) do
  dap.configurations[lang] = {
    {
      type = "pwa-node",
      request = "launch",
      name = "Rodar arquivo atual (tsx)",
      program = "${file}",
      cwd = "${workspaceFolder}",
      runtimeExecutable = "node",
      runtimeArgs = { "--import", "tsx" },
      sourceMaps = true,
      skipFiles = { "<node_internals>/**", "node_modules/**" },
    },
    {
      type = "pwa-node",
      request = "attach",
      name = "Anexar a processo (--inspect)",
      processId = require("dap.utils").pick_process,
      cwd = "${workspaceFolder}",
    },
  }
end
