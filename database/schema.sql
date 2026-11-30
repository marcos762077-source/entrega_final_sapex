-- ============================================================================
-- Resíduo — Plataforma Digital para Gestão Empresarial Sustentável
-- Schema MySQL — alinhado ao ODS 12 (Consumo e Produção Responsáveis)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS residuo_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE residuo_db;

-- ----------------------------------------------------------------------------
-- Empresas cadastradas na plataforma
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS empresas (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  nome_fantasia     VARCHAR(150) NOT NULL,
  razao_social      VARCHAR(150),
  cnpj              CHAR(14) NOT NULL UNIQUE,
  porte             ENUM('mei', 'pequeno', 'medio', 'grande') NOT NULL DEFAULT 'pequeno',
  setor             VARCHAR(80) NOT NULL,
  email             VARCHAR(150) NOT NULL UNIQUE,
  senha_hash        VARCHAR(255) NOT NULL,
  criado_em         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- Usuários vinculados a uma empresa (gestores/colaboradores com acesso)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  empresa_id        INT NOT NULL,
  nome              VARCHAR(120) NOT NULL,
  email             VARCHAR(150) NOT NULL UNIQUE,
  senha_hash        VARCHAR(255) NOT NULL,
  papel             ENUM('admin', 'gestor', 'colaborador') NOT NULL DEFAULT 'gestor',
  criado_em         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- Tipos de recurso monitorados (permite adicionar novos sem alterar schema)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recursos (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  chave             VARCHAR(40) NOT NULL UNIQUE,   -- ex.: 'agua', 'energia'
  nome_exibicao     VARCHAR(80) NOT NULL,           -- ex.: 'Água'
  unidade_medida    VARCHAR(20) NOT NULL            -- ex.: 'm3', 'kWh', 'kg'
) ENGINE=InnoDB;

INSERT INTO recursos (chave, nome_exibicao, unidade_medida) VALUES
  ('agua', 'Água', 'm3'),
  ('energia', 'Energia elétrica', 'kWh'),
  ('materia_prima', 'Matéria-prima', 'kg'),
  ('residuo', 'Resíduo gerado', 'kg')
ON DUPLICATE KEY UPDATE nome_exibicao = VALUES(nome_exibicao);

-- ----------------------------------------------------------------------------
-- Registros de consumo/produção informados pela empresa
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS consumos (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  empresa_id        INT NOT NULL,
  recurso_id        INT NOT NULL,
  quantidade        DECIMAL(12,2) NOT NULL,
  data_registro     DATE NOT NULL,
  observacao        VARCHAR(255),
  criado_em         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE CASCADE,
  FOREIGN KEY (recurso_id) REFERENCES recursos(id),
  INDEX idx_consumos_empresa_data (empresa_id, data_registro)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- Metas de sustentabilidade definidas pela empresa
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS metas (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  empresa_id        INT NOT NULL,
  recurso_id        INT NOT NULL,
  percentual_reducao DECIMAL(5,2) NOT NULL,   -- ex.: 15.00 (%)
  data_inicio       DATE NOT NULL,
  data_fim          DATE NOT NULL,
  status            ENUM('em_andamento', 'concluida', 'nao_atingida') NOT NULL DEFAULT 'em_andamento',
  criado_em         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE CASCADE,
  FOREIGN KEY (recurso_id) REFERENCES recursos(id)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- Recomendações geradas pelo módulo de IA/ML a partir dos dados de consumo
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recomendacoes (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  empresa_id        INT NOT NULL,
  recurso_id        INT,
  titulo            VARCHAR(150) NOT NULL,
  descricao         TEXT NOT NULL,
  gerado_em         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  lida              BOOLEAN NOT NULL DEFAULT FALSE,
  FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE CASCADE,
  FOREIGN KEY (recurso_id) REFERENCES recursos(id)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- Histórico de análises geradas pelo Consultor de IA (OpenAI/Gemini)
-- Guarda os campos fixos enviados pelo formulário e o plano de ação
-- devolvido pela IA, já separado nas 3 partes do método exigido.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS analises_ia (
  id                    INT AUTO_INCREMENT PRIMARY KEY,
  empresa_id            INT NOT NULL,
  consumo_agua          DECIMAL(12,2) NOT NULL,   -- m³/mês, informado no formulário
  consumo_energia       DECIMAL(12,2) NOT NULL,   -- kWh/mês, informado no formulário
  num_funcionarios      INT NOT NULL,
  recursos_utilizados   VARCHAR(500) NOT NULL,
  infraestrutura        VARCHAR(500) NOT NULL,
  objetivo              VARCHAR(500) NOT NULL,
  diagnostico           TEXT NOT NULL,
  sugestoes_curto_prazo JSON NOT NULL,
  investimentos_futuros JSON NOT NULL,
  criado_em             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (empresa_id) REFERENCES empresas(id) ON DELETE CASCADE,
  INDEX idx_analises_ia_empresa (empresa_id, criado_em)
) ENGINE=InnoDB;
