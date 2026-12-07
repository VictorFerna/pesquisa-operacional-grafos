// Os três comandos de criação são destinados à condição indexada.
CREATE RANGE INDEX idx_usuario_email IF NOT EXISTS FOR (u:Usuario) ON (u.email);
CREATE RANGE INDEX idx_usuario_idade IF NOT EXISTS FOR (u:Usuario) ON (u.idade);
CREATE RANGE INDEX idx_usuario_cidade IF NOT EXISTS FOR (u:Usuario) ON (u.cidade);

// Configure os parâmetros no seu cliente Cypher antes de executar as consultas.
MATCH (u:Usuario)
WHERE u.email = $email
RETURN u.nome, u.email;

MATCH (u:Usuario)
WHERE u.idade >= $idade_minima AND u.idade <= $idade_maxima
RETURN count(u) AS usuarios;

MATCH (u:Usuario)-[:SEGUE]->(v:Usuario)
WHERE u.cidade = $cidade
RETURN count(v) AS relacionamentos;
