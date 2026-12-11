import streamlit as st
import json
import hashlib
from io import StringIO
from io import BytesIO

# ===============================
# DEFINIÇÕES DAS VIRTUDES
# ===============================

TEXTOS_VIRTUDES = {
    "Ardiloso": {"descricao": "Um caminho de golpes sujos, batalhas travadas na mente.", "efeito": "Dano e Resistência reduzidos pela metade; ganha 20 de Intelecto para cada 5 níveis e os Críticos são reduzidos em 1. Crítico só arranca membro caso seja 20 natural."},
    "Protetor": {"descricao": "A proteção de quem você se importa sempre vem a ser sua prioridade, sempre querendo acompanhá-los em situações de risco e tomando a frente do perigo.", "efeito": "Sua Resistência entra como Vida Temporária. Ela não se recupera por curas normais, mas ao fim da batalha se recupera ao máximo. Tem -2 de Velocidade para cada 2 níveis e ganha +2 de Resistência a cada 2 níveis."},
    "Brutal": {"descricao": "Você não se importa com mais nada durante a batalha, pois seu único objetivo é matar e destruir seus inimigos. Não para de bater até seus inimigos morrerem e, se tentarem fugir, fará de tudo para ir atrás.", "efeito": "+12 de Dano e +6 de Acerto para cada 10 níveis. Não possui ações de esquiva."},
    "Sagacidade": {"descricao": "Aquele que pensa antes de agir, tomando decisões rápidas e certeiras, com alta desconfiança de todos, e incapaz de tomar atitudes de colocar sua vida em risco rapidamente.", "efeito": "Para cada 25 de Velocidade, ganha +15 de Intelecto e -7 de Dano."},
    "Honrado": {"descricao": "Você não é capaz de quebrar seus ideais do que é o certo; não pode atacar alguém que esteja com enfermidade causada por outra pessoa.", "efeito": "Vontade atual vai para Dano e Resistência. Em testes de Vontade para fazer algo contra sua honra, o teste aumenta em 5 para cada 2 níveis."},
    "Duelista": {"descricao": "Você se enxerga como o único capaz de carregar o peso da batalha, evitando que seus aliados entrem em combate o máximo possível.", "efeito": "Ao escolher um alvo, ambos entram em Duelo Justo, recebendo +15 em Acerto e Dano um contra o outro para cada 5 níveis seus. Se um dos duelistas atacar ou for atacado por um terceiro, ambos ficam com desvantagem nas rolagens."},
    "Determinação": {"descricao": "Uma mentalidade baseada em persistência, resistência e força. Quanto mais difícil fica a batalha, mais o personagem se recusa a desistir.", "efeito": "Ganha +5 de Resistência e Dano a cada 25 de Vida perdida. Ao escolher um inimigo como alvo, deve continuar tentando enfrentá-lo; se abandonar voluntariamente o confronto para atacar outro alvo, sofre 2 desvantagens em todas as rolagens por 2 turnos."},
    "Egocêntrico": {"descricao": "Você se enxerga como poderoso em batalha, não obedecendo ou dando importância para quem é mais fraco.", "efeito": "Após receber 3 golpes com sucesso, ganha 1 dado a mais (uma vez). Quando tem mais atributo que o oponente, ganha um d4 a mais no resultado do dado em rolagens desse atributo."},
    "Pacifista": {"descricao": "Não é capaz de matar e tenta impedir que assim o façam, pois toda a vida é sagrada.", "efeito": "Só consegue contra-atacar. Contra-ataques são uma ação garantida com dobro de dano. O mínimo de Vida que o oponente pode ficar é 1 ponto e não arrancam membros."},
    "Coletivista": {"descricao": "Lutar é um fardo grande demais para se fazer sozinho; sempre tente apoiar seus aliados em qualquer decisão.", "efeito": "Para cada aliado, aumente seus bônus em 20 pontos e seus aliados ganham 10 de Vontade para cada outro aliado em campo. Sozinho, sua Resistência cai pela metade."},
    "Impulsividade": {"descricao": "Sempre age antes de pensar, pois pensar muito é pra nerds.", "efeito": "Para cada 25 de Velocidade ganha +15 de Dano e perde 5 de Intelecto. Caso zere o Intelecto, diminua diretamente o Acerto."},
    "Colosso": {"descricao": "Um gigante talvez não em estatura, mas na capacidade de aguentar danos e continuar de pé; as dores da batalha só servem de incentivo para continuar lutando.", "efeito": "Para cada 50 de dano tomado, ganha +15 de Defesa. Os ganhos de Defesa são diminuídos da Velocidade."},
    "Persistente": {"descricao": "Aquele que, mesmo em situações conturbadas, ainda tenta; e, se falha, tenta novamente.", "efeito": "Toda vez que tirar fracasso no dado, ganha 1 acúmulo. Cada acúmulo equivale a +15 de Resistência e Acerto. Máximo de 6 acúmulos; pode gastar qualquer quantidade a qualquer momento."},
    "Redentor": {"descricao": "A virtude daqueles que fariam de tudo por aqueles a quem se importam, custando o que custar.", "efeito": "Esta Virtude causa só metade do dano. Ao gastar sua ação tática acolhendo, confortando ou realizando ações similares, concede Vida Temporária. Não pode conceder novamente até que a Vida Temporária se zere."},
    "Cativante": {"descricao": "A alma da festa, aquele que sabe o que dizer para motivar aliados e enlouquecer inimigos, com presença impossível de ignorar que preenche o coração de seus aliados.", "efeito": "Ao longo da batalha, sempre que tirar +15 no dado, seus aliados ganham +15 de Vontade. Esse ganho é Motivação, um valor acumulativo que dura a batalha. Cativantes levam o dobro de dano."},
}

# Nomes antigos usados em versões anteriores da ficha.
ALIASES_VIRTUDES = {
    "Brutalidade": "Brutal", "Honra": "Honrado", "Ego": "Egocêntrico", "Pacifismo": "Pacifista"
}

# Catálogo de Haki: as escolhas são separadas por Virtude e trilha.
# Cada entrada contém o texto de regra correspondente ao Livro de Regras 1.4.0.
HAKI_CATALOGO = {
"Ardiloso": {
"armamento": ["Golpes furtivos dão 2d12 a mais por grau do Haki do Armamento.", "Dano de Haki do Armamento não é diminuído.", "Crítico com Haki do Armamento dá Fraqueza grau 1 por 2 rodadas.", "Ao acertar crítico, ganhe +15 em Haki do Armamento.", "Críticos com Haki do Armamento têm dano 3x maior."],
"visao": ["Ao acertar golpe furtivo, seu Haki da Visão aumenta em 10.", "Com Haki da Visão maior que o alvo, golpes furtivos não são percebidos por passivas de Haki.", "Para cada grau de Haki da Visão, +25 de dano em golpes furtivos.", "A cada 2 graus de Haki da Visão, diminua o crítico em 1.", "Por rodada furtivo, +25 de Haki da Visão; a cada 5 rodadas, diminua o crítico em 1. Bônus descartados ao sair do furtivo."],
"rei": ["Ao ativar Haki do Rei, fique Furtivo Mestre por 2 rodadas (3 usos por arco); não é detectado por Haki da Visão e dano de Haki do Armamento não é diminuído.", "Ao ativar Haki do Rei e atacar, não aplique a redução da Virtude nesse golpe.", "Ao entrar em modo furtivo, seja Furtivo Mestre por turnos iguais ao grau do Haki do Rei; restaura ao fim da batalha.", "Ganhe +30 de bônus de Haki do Rei por turno furtivo.", "O crítico diminui em 1 por ativação do Haki do Rei (intervalo de 5 rodadas)."]},
"Protetor": {"armamento": ["Sangramento e Veneno têm o dano diminuído pelo grau do Haki do Armamento x10 no turno.", "Em ações defensivas, Haki do Armamento aumenta em x1d3.", "Ao defender um aliado, diminua o dano recebido em 25 x grau do Haki do Armamento.", "Toda vez que for acertado, ganhe 10 de Resistência x grau do Haki do Armamento (duração do arco).", "Ganhe 200 de HP x grau do Haki do Armamento."], "visao": ["Ao entrar na frente de golpe que acertaria um aliado, ganhe mais 1 dado a cada 2 graus de Haki da Visão.", "Para bloqueios, some Haki da Visão para diminuir danos.", "Para cada dado rolado em ação defensiva, ganhe +10 de Haki da Visão.", "A cada 25 pontos de evolução do Haki da Visão, ganhe +2d6x5 de Resistência.", "Role o dobro de dados em uma ação defensiva."], "rei": ["Some Haki do Rei em Resistência por ativação (limite de 3 ativações).", "Resistência soma dobrada em Vontade ao usar Haki defensivamente.", "Cure 1/4 da Vida total ao ativar Haki do Rei (4 usos por batalha).", "Dobre sua Resistência ao defender com Haki do Rei.", "Ignore efeitos e tipos de golpes ao bloquear com Haki do Rei."]},
"Brutal": {"armamento": ["Adicione Haki do Armamento no dano de Sangramento.", "Adicione o dano de Sangramento inimigo em seu Haki do Armamento, sem incluir o dano da habilidade anterior.", "Ganhe grau de Sangramento inimigo x10 em Haki do Armamento.", "Alvos sangrando perdem a Ação Tática.", "Ao acertar golpe com Haki do Armamento, o Sangramento atual causa dano novamente e aumenta o grau em 1."], "visao": ["Adicione metade do seu Haki da Visão ao dano.", "A cada grau de Haki da Visão, golpes Multi-Hit dão um dado respectivo a mais.", "Ao acertar Multi-Hit, ganhe dados rolados x10 em Haki da Visão durante a batalha.", "O valor para dar contra-ataques diminui em 1 por grau de Haki da Visão.", "Multiplique a quantidade de dados rolados em Multi-Hit por cada grau do Haki da Visão."], "rei": ["Ao usar Haki do Rei, dê o dano de Sangramento atual 2 vezes a quem estiver sangrando.", "Multiplique por 2 a quantidade de dados em Multi-Hit durante o uso do Haki do Rei.", "Aumente o Sangramento inimigo para grau 3 ao usar Haki do Rei.", "Multi-Hit muda de d20 para d20+d12 durante uso do Haki do Rei.", "Os efeitos positivos do dado dobram ao usar Haki do Rei."]},
"Sagacidade": {"armamento": ["Adicione Intelecto ao dano no Haki do Armamento.", "Em golpes com Haki do Armamento, diminua o crítico em 1.", "Teste de Intelecto contra defesa inimiga; ao passar, ganhe +20 em Haki do Armamento.", "A cada 25 de Haki do Armamento além do bônus do grau, ganhe +25 de Intelecto.", "Perca o debuff da Virtude em golpes 15+ com Haki do Armamento."], "visao": ["Esquivas ganham 1 dado a mais para cada 75 de Haki da Visão além do bônus do grau.", "Para todo acerto que fizer, ganhe +10 em Haki da Visão.", "Adicione Intelecto como atributo extra para cálculo de Haki da Visão.", "Role 1d2 no começo do turno; para cada 2 graus de Haki da Visão, aumente o resultado em +1 e multiplique o acerto de um golpe por ele (intervalo de 3 rodadas).", "Ao usar Haki da Visão, ele aumenta equivalente ao seu nível (uma vez a cada 3 rodadas)."], "rei": ["Ao usar Haki do Rei, ganhe +30 de Intelecto (3 usos por batalha).", "Ganhe +15 de Intelecto por condição negativa perdida ao usar Haki do Rei.", "Adicione Intelecto x2 em Haki do Rei.", "O bônus de Haki do Rei dura um turno a mais para cada 70 de Intelecto.", "Ao usar Haki do Rei, dê seu Intelecto em dano direto e cause Fadigado por 1 turno a mais em quem não resistir."]},
"Honrado": {"armamento": ["Toda vez que tirar 15+ no dado, receba +2 em Haki do Armamento.", "Para cada 25 de Haki do Armamento, ganhe +5 de Resistência e Dano.", "Todo ponto de Vontade ganho é dobrado se tiver levado dano de oponente que tirou 15+.", "Role 1d4x10 de Vontade para cada grau de Haki do Armamento no começo da batalha.", "Adicione Vontade x1d grau de Haki do Armamento em teste de bloqueio."], "visao": ["Para cada 30 de Haki da Visão, ganhe +5 de Vontade.", "Ao tirar 15+ em teste com Haki da Visão, ganhe +20 de Vontade.", "Sempre que for acertado, ganhe 1d4x2 de Haki da Visão (duração do arco).", "Para cada 2 graus de Haki da Visão, ganhe 1d8x10 de Vontade no começo da batalha.", "Para cada 50 de Haki da Visão, ganhe uma rerrolagem de teste."], "rei": ["Ao ativar Haki do Rei, ganhe +25 de Vontade por grau do Haki (uma vez por batalha).", "Ao usar Haki do Rei, ganhe +20 de Vontade por condição de status da qual se livrar.", "Ganhe +25 de Haki do Rei a cada uso consecutivo (máximo 5 usos).", "Ganhe +20 de Dano e Resistência por cada 15+ em dados usando Haki do Rei.", "Ao ativar Haki do Rei, cause 25 de dano na Vida direta do inimigo por cada 50 de Vontade."]},
"Duelista": {"armamento": ["Ganhe 2d4 de Haki do Armamento a mais para cada 10 de Haki do Armamento que seu oponente tiver a mais que você.", "Uma vez a cada 2 rodadas, ganhe +25 em Haki do Armamento; zera quando não atacar o mesmo alvo.", "Ryou ativa com 16 no dado.", "Ao ser acertado, adicione seu Haki do Armamento x2 em Resistência.", "Seu oponente não ganha bônus de suas habilidades (uma batalha escolhida por arco)."], "visao": ["Para cada inimigo na batalha, seu Haki da Visão aumenta em 25.", "Sempre que esquivar, seu próximo ataque ganha 3d6 a mais em Haki da Visão.", "Adicione seu Haki da Visão no cálculo de dano.", "Se seu Haki da Visão for 50 pontos maior que o do oponente, ganhe +1d20.", "Poderá selecionar até dois inimigos sem receber nenhum tipo de debuff."], "rei": ["Ao usar Haki do Rei, ganhe os bônus de sua habilidade sem passá-la ao inimigo por 2 rodadas (intervalo de 3 rodadas após o efeito passar).", "Ao usar Haki do Rei contra alguém com grau menor, ganhe a diferença entre os Hakis em dano no próximo golpe.", "Ao acertar golpe com Haki do Rei, o alvo fica com Fraqueza grau 2 pela próxima rodada (intervalo de 4 rodadas).", "Haki do Rei fica x2 contra um alvo (uma vez por arco).", "Ao usar Haki do Rei, ganhe +100 de Vontade por inimigo derrotado neste arco (uma vez por batalha)."]},
"Determinação": {"armamento": ["Para cada 45 de Haki do Armamento natural, ganhe +1d20x10 de Vida.", "Após ser acertado, teste Haki do Armamento e ignore essa quantidade do dano recebido.", "Ao acertar golpe com Haki do Armamento, dê sua Vontade dobrada de dano, ignorando Resistência se tirar 18+.", "Se acertar crítico, adicione sua Resistência com Haki do Armamento ao dano.", "Adicione uma quantidade escolhida de Vida aos danos de Haki do Armamento durante uma batalha; perca essa quantidade de Vida escolhida."], "visao": ["A quantia de Intelecto em Haki da Visão é 1,5x maior.", "Adicione seu nível x5 em Haki da Visão.", "Para cada 30 de Haki da Visão, ganhe +4d6 de Dano.", "Em sucesso ou crítico, o próximo dado pode ser rerrolado uma vez por grau de Haki da Visão.", "Ao escolher um alvo, pelo resto do arco, seu Haki da Visão aumenta em 3x em ações contra ele."], "rei": ["Ao entrar em Morrendo, deixe todos os inimigos em campo com Fadigado por 2 turnos.", "Teste Vontade + Haki do Rei; cure o resultado em Vida (gasta um uso do Haki do Rei).", "Ao usar Haki do Rei, passe todas as condições de status que te afligem para algum inimigo.", "Ao usar habilidade com Haki do Rei, seu oponente não poderá negá-la.", "Ao entrar em Morrendo, gaste Haki do Rei para voltar à Vida cheia; cada uso reduz sua Vida máxima em 30 pontos."]},
"Egocêntrico": {"armamento": ["Se seu Haki do Armamento for maior que o do inimigo, ganhe +20 de Haki do Armamento.", "Se seu grau de Haki do Armamento for maior, ganhe +30 por grau de diferença.", "Se empatar, a cada 3 rodadas teste; ao passar, o Haki inimigo é considerado um grau menor contra você.", "Some seu nível x10 ao bônus de Haki do Armamento.", "A cada 2 graus de Haki do Armamento, ganhe 1d20 a mais."], "visao": ["Para cada 20 pontos a mais que o oponente em Haki da Visão, ganhe 2d6 a mais de Haki da Visão.", "Para cada grau de Haki da Visão a mais por pessoas em campo, ganhe +10 de Haki da Visão.", "Ao acertar dado 18+, cause Fraqueza grau 2 por 1 turno; aumenta 1 turno a cada 50 de Haki da Visão.", "Ganhe 1d20 a mais para cada 2 graus de Haki da Visão.", "Para cada dado a mais que tiver, ganhe 50 de Haki da Visão."], "rei": ["Se seu Haki do Rei for maior que o do oponente, ganhe +20 em seus atributos.", "Ao usar Haki do Rei contra inimigo, divida seu Haki do Rei por cada atributo e subtraia esse valor dos atributos do oponente.", "Ao usar Haki do Rei, escolha um atributo; considere-o 1 ponto maior que o atributo respectivo do oponente.", "Se oponente tiver Haki do Rei maior, em Disputa de Haki considere o valor do dado para definir o ganhador.", "Ao acertar golpe com Haki do Rei, escolha Fraqueza 3 por 2 rodadas ou Fadigado por 1 rodada (intervalo de 3 rodadas)."]},
"Pacifista": {"armamento": ["Ao ser acertado, pode bloquear com Haki do Armamento; para cada 50 de dano recebido, cure 1d20 de Vida.", "Para cada 25 de dano que alguém levaria, ganhe +1 de Haki do Armamento.", "Para se defender de golpes mentais, seu Haki é dobrado.", "Ao usar Haki do Armamento, seu dano é considerado Mental.", "Role 2d8; se tirar 1 ou 8 em um deles, poderá atacar neste turno."], "visao": ["Ao contra-atacar, role 1d4; se tirar par, seu Haki da Visão aumenta em 1,5x durante o contra-ataque.", "Ao esquivar, role 1 dado a mais para cada grau de Haki da Visão.", "Diminua o crítico em 1 para cada grau de Haki da Visão.", "Ao esquivar, role 1d6x10 e ganhe esse valor em Haki da Visão (intervalo de 3 rodadas).", "Ao acertar inimigo com dano crítico, esse dano aumenta em 2x."], "rei": ["Ao usar Haki do Rei, poderá atacar neste e no próximo turno.", "Ao contra-atacar com Haki do Rei, o bônus de Haki do Rei é x2.", "Ao usar Haki do Rei, seu efeito é estendido por mais um turno.", "Ao ativar Haki do Rei, libere aliados de condições de status atuais ou novas por 3 turnos (intervalo de 3 turnos após passar).", "Ao usar Haki do Rei, sua Vontade aumenta em x3 (1 uso a cada 5 rodadas)."]},
"Coletivista": {"armamento": ["Ganhe +10 de Haki do Armamento por aliado.", "Toda vez que um aliado levar dano, ganhe 2d6 de Haki do Armamento.", "Durante ação em conjunto, seu Haki do Armamento aumenta em 25 por aliado.", "Impact ganha x1d da quantidade de aliados em dano.", "Todo turno de aliado numa batalha dá +10 de Haki do Armamento."], "visao": ["Ganhe +10 de Haki da Visão por aliado.", "Compartilhe metade do seu Haki da Visão com aliados.", "Ao esquivar, ganhe +20 de Haki da Visão por aliado (bônus reseta ao ser acertado).", "Para cada grau de Haki da Visão aliado, ganhe +20 de Haki da Visão.", "Todos os aliados ganham +25 de Haki da Visão por grau do seu Haki da Visão."], "rei": ["Ao ativar Haki do Rei, dê +10 por grau de Haki do Rei para aliados.", "Ao usar Haki do Rei, ganhe +25 de Haki do Rei por aliado.", "Ao ativar Haki do Rei, seus aliados são livres de 2 condições de status.", "Ao ativar Haki do Rei, aliados não recebem dano de fontes passivas pelo resto do turno (intervalo de 2 rodadas).", "Dê o bônus de seu Haki do Rei para seus aliados na próxima ação (intervalo de 5 rodadas)."]},
"Impulsividade": {"armamento": ["Golpes com Haki do Armamento dão +1d4x5 de dano para cada 30 de Velocidade.", "Some Velocidade como atributo extra para Haki do Armamento.", "Ao acertar sucesso em golpe com Haki do Armamento, ganhe 1d4x10 de Velocidade.", "Some o último Teste de Deslocamento x2 em Haki do Armamento a cada 3 rodadas.", "Ganhe a quantidade de Vida perdida como Velocidade, limitada ao Haki do Armamento atual."], "visao": ["Toda Ação de Deslocamento ganha 1d6 de Haki da Observação por batalha.", "Ao usar Haki da Observação, ganhe 1d6x10 (limite: grau do Haki da Observação).", "Ao esquivar de ataque, ganhe mais uma Ação de Deslocamento no próximo turno.", "Ao falhar em teste, rerrole com 1 dado a mais por grau de Haki da Visão; um uso por grau.", "Para cada Ação de Deslocamento, ganhe +15 de Haki da Visão (duração do arco)."], "rei": ["Ao usar Haki do Rei, seu Deslocamento é dobrado neste turno.", "Ao usar Haki do Rei, some Velocidade no bônus.", "Ao usar Haki do Rei, Velocidade vai para Força, M.A. e Elemento.", "Condições negativas removidas ao ativar Haki do Rei concedem +45 de Velocidade por condição.", "Adicione seu Deslocamento das 3 últimas rodadas em Haki do Rei (cooldown de 2 rodadas; não acumula)."]},
"Colosso": {"armamento": ["Para cada 2 graus de Haki do Armamento, ganhe +1 dado em ações de bloqueio.", "Some Defesa natural como atributo extra de Haki do Armamento.", "Se levar dano no valor do seu Haki do Armamento, ganhe +50 de Haki do Armamento.", "Some o último teste de bloqueio no próximo bloqueio (intervalo de 3 rodadas).", "Para cada 2 graus de Haki do Armamento, ganhe 100 de Defesa."], "visao": ["Tenha +20 de dano por grau de Haki da Visão.", "Ao tirar crítico, ganhe o bônus do segundo Haki da Visão sem considerar Vontade em dano no próximo turno.", "Para cada 200 de dano causado, ganhe +25 de Haki da Visão.", "Para cada 200 de dano recebido, ganhe +25 de Haki da Visão.", "Seu bônus de Haki da Visão é somado em dano."], "rei": ["Ao usar Haki do Rei, ganhe +100 de dano e Defesa durante o próximo turno.", "Ao usar Haki do Rei, sua Defesa é diminuída da próxima rolagem inimiga (intervalo de 3 rodadas).", "Ao usar Haki do Rei, Defesa é somada ao seu maior atributo entre Força, Elemento e M.A.", "Condições negativas removidas ao ativar Haki do Rei recuperam 50 de Vida por condição.", "Sua Defesa não pode ser ignorada por danos (um uso por grau do Haki do Rei)."]},
"Persistente": {"armamento": ["Ao tirar sucesso em teste de bloqueio com Haki do Armamento, role 1d2; se tirar 2, ganhe 2 acúmulos.", "Seu grau de Haki do Armamento é ganho em acúmulos ao levar dano crítico.", "Some seu grau de Haki do Armamento +10 ao valor dos acúmulos.", "Uma vez por batalha, ganhe a quantidade de falhas tiradas no combate como acúmulos.", "O valor dos acúmulos é dobrado."], "visao": ["O limite de acúmulos aumenta em 1 para cada grau de Haki da Visão.", "Ao tirar falha crítica, aumente o limite de acúmulos em 2.", "Não gaste um acúmulo por nível de Haki da Visão por batalha.", "Ganhe +10 no valor dos acúmulos por falha no dado.", "Se aumentar o limite de acúmulos, ganhe +2 adicionais."], "rei": ["Uma vez por batalha, ao ativar Haki do Rei, ganhe o limite de acúmulos.", "Ao falhar em rolagem de ação com Haki do Rei, pode gastar todos os acúmulos; valor dobrado e rolagem considerada crítica (mínimo 10 acúmulos).", "Ao usar Haki do Rei, ganhe +2 no limite de acúmulos se tirar falha.", "Para cada condição negativa removida com Haki do Rei, ganhe +2 acúmulos.", "O valor dos acúmulos é dobrado ao usar Haki do Rei e ganhe 2 acúmulos."]},
"Redentor": {"armamento": ["Cure seu grau de Haki do Armamento x10 da Vida Temporária criada por você, uma vez por Vida Temporária.", "Suas Vidas Temporárias se curam 1d (seu grau de Haki) x5 ao final de todo turno.", "Quando seu escudo for quebrado, o atacante recebe sua Vontade como Dano de Haki direto.", "Se levar dano, pode fazer um aliado perder o escudo para você ganhá-lo; o aliado perde a Vida do escudo da Vida direta dele.", "Some seu Haki do Armamento (sem Vontade) x3 para criação de Vidas Temporárias."], "visao": ["Cure o grau do Haki da Visão x10 da Vida Temporária de um aliado por rodada.", "Quando escudo de Vida gerado por você for zerado, teste Haki da Visão (DT grau x50); se passar, fica com 25 pontos em vez de zerar.", "Danos de condição não causam dano na Vida Temporária dada por você.", "Se fizer ação completa para criar escudo de Vida Temporária, some o bônus (sem Vontade) do Haki da Visão à Vida do escudo.", "Escudos criados por você têm +1,5x a cada 2 graus do seu Haki."], "rei": ["Poderá somar o bônus de Haki do Rei para Vidas Temporárias.", "Se fizer Vida Temporária usando Haki do Rei, ganhará o dobro de Vida.", "Ao usar Haki do Rei, cure completamente uma Vida Temporária criada por você.", "Ao usar Haki do Rei, dobre a Vida de uma Vida Temporária criada por você.", "Una todas as Vidas Temporárias em uma para si; danos dados a aliados passam a ir para você, mesmo se o escudo cair (um uso por batalha)."]},
"Cativante": {"armamento": ["Ao usar Haki do Armamento em crítico, dê Confusão por 2 turnos.", "Seu grau de Haki do Armamento no começo da batalha é dado como quantidade de turnos que seu inimigo fica com Fraqueza.", "Some seu grau de Haki do Armamento +5 no valor das Motivações.", "Uma vez a cada 5 turnos, dê a quantidade de acúmulos x5 no atributo mais alto do aliado.", "O valor das Motivações é dobrado."], "visao": ["Se inimigo estiver com Confusão, teste Haki da Visão (DT grau x50); se passar, a Confusão rola 2 dados a mais e escolha o efeito.", "Toda Fraqueza causada pode durar 1 turno para cada 2 graus de Haki da Visão, em vez do original.", "Condições de Fraqueza ou Confusão causadas por você serão um grau maior se tiver mais Haki da Visão que o oponente.", "Sempre que esquivar, conceda 2 níveis de Motivação a aliados.", "Se seu Haki da Visão for um grau maior que o oponente, ele rola com desvantagem."], "rei": ["Ao usar Haki do Rei, conceda 3 níveis de Motivação para aliados.", "Se tirar sucesso no uso de Haki do Rei, o valor das Motivações aumenta em 5.", "Usos do Haki do Rei rolam com 2 dados a mais.", "Falhar em rolagens com Haki do Rei concede 3 níveis de Motivação.", "Se aliados tiverem pelo menos 15 níveis de Motivação ao usar Haki do Rei, também ganham seu bônus na próxima ação; zere os níveis de Motivação."]}
}

TRILHAS_HAKI = {"armamento": "Armamento", "visao": "Visão", "rei": "Rei"}

def criar_virtudes_padrao():
    return {
        nome: {"descricao": dados["descricao"], "efeito": dados["efeito"],
               "habilidades": [], "haki": {trilha: [] for trilha in TRILHAS_HAKI}}
        for nome, dados in TEXTOS_VIRTUDES.items()
    }



# ===============================
# CONFIGURAÇÃO
# ===============================
st.set_page_config(page_title="Ficha de Personagem - OnePica RPG", layout="wide")

st.title("Ficha de Personagem - One Pica RPG")

st.markdown("""
<style>
img {
    border-radius: 50%;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.avatar-img div img {
    transition: 0.25s ease;
    cursor: pointer;
}

.avatar-img div img:hover {
    transform: scale(2.2);
    position: relative;
    z-index: 999;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
.avatar-img {
    overflow: visible !important;
}
</style>
""", unsafe_allow_html=True)



st.markdown("---")

# ===============================
# FUNÇÕES DE SALVAR/CARREGAR
# ===============================
def salvar_ficha(data):
    json_data = json.dumps(data, ensure_ascii=False, indent=4)
    st.download_button(
        label="💾 Baixar Ficha (.json)",
        data=json_data,
        file_name=f"Ficha_{data['nome'] or 'Personagem'}.json",
        mime="application/json",
    )

def carregar_ficha(upload):
    stringio = StringIO(upload.getvalue().decode("utf-8"))
    data = json.load(stringio)

    # Campos simples
    for campo in [
        "nome", "titulo", "afiliacao", "origem",
        "vida_maxima", "vida_atual",
        "proficiencias", "estilo_luta",
        "historia", "aparencia", "anotacoes"
    ]:
        if campo in data:
            st.session_state[campo] = data[campo]

    if "imagem" in data and data["imagem"]:
        st.session_state["imagem_personagem"] = BytesIO(data["imagem"].encode("latin1"))

    # Raça
    st.session_state["raca"] = data.get("raca", "")
    st.session_state["versao"] = data.get("versao", "V1")
    st.session_state["raca_select"] = st.session_state["raca"]
    st.session_state["versao_raca_select"] = st.session_state["versao"]
    
    #Hibrido
    st.session_state["hibrido_raca_primaria"] = data.get(
    "hibrido_raca_primaria",
    ""
)

    st.session_state["hibrido_versao_primaria"] = data.get(
    "hibrido_versao_primaria",
    "V1"
)

    st.session_state["hibrido_raca_secundaria"] = data.get(
    "hibrido_raca_secundaria",
    ""
)

    st.session_state["hibrido_versao_secundaria"] = data.get(
    "hibrido_versao_secundaria",
    "V1"
)

    # Subatributos
    st.session_state["subatributos"] = data.get("subatributos", {
        "forca": 0,
        "intelecto": 0,
        "resistencia": 0,
        "velocidade": 0,
        "elemental": 0,
        "ma": 0,
        "vontade": 0
    })

    for k, v in st.session_state["subatributos"].items():
        st.session_state[f"sub_{k}"] = v

    # Haki
    st.session_state["haki_armamento"] = data.get("haki_armamento", "Nenhum")
    st.session_state["haki_observacao"] = data.get("haki_observacao", "Nenhum")
    st.session_state["haki_conquistador"] = data.get("haki_conquistador", "Nenhum")

    # Listas
    if "passivas" in data:
        st.session_state["passivas"] = data["passivas"].copy()

    if "habilidades" in data:
        st.session_state["habilidades"] = data["habilidades"].copy()
    
    if "ataques" in data:
        st.session_state["ataques"] = data["ataques"].copy()
    
    if "modos" in data:
        st.session_state["modos"] = data["modos"].copy()
    
    # Virtudes: mantém compatibilidade com fichas antigas
    virtudes_carregadas = data.get("virtudes", {})
    virtudes_padrao = criar_virtudes_padrao()
    virtudes_final = {}

    # Migra nomes antigos e mantém as escolhas já feitas nas fichas anteriores.
    for nome_antigo, nome_novo in ALIASES_VIRTUDES.items():
        if nome_antigo in virtudes_carregadas and nome_novo not in virtudes_carregadas:
            virtudes_carregadas[nome_novo] = virtudes_carregadas[nome_antigo]

    for nome, padrao in virtudes_padrao.items():
        carregada = virtudes_carregadas.get(nome, {})
        haki_salvo = carregada.get("haki", {})
        haki_final = {}
        for trilha in TRILHAS_HAKI:
            itens = haki_salvo.get(trilha, []) if isinstance(haki_salvo, dict) else []
            # Aceita somente identificadores/textos que ainda existam no catálogo.
            haki_final[trilha] = list(itens) if isinstance(itens, list) else []
        virtudes_final[nome] = {
            "descricao": padrao["descricao"],
            "efeito": padrao["efeito"],
            "habilidades": carregada.get("habilidades", []).copy(),
            "haki": haki_final,
        }

    # Limpa o estado visual dos checkboxes ao trocar/carregar uma ficha,
    # para que as escolhas da ficha anterior não prevaleçam sobre o JSON.
    for chave_widget in list(st.session_state.keys()):
        if str(chave_widget).startswith("sel_haki_"):
            del st.session_state[chave_widget]

    st.session_state["virtudes"] = virtudes_final
    virtude_salva = data.get("virtude_selecionada", "Ardiloso")
    virtude_salva = ALIASES_VIRTUDES.get(virtude_salva, virtude_salva)
    st.session_state["virtude_selecionada"] = (
        virtude_salva if virtude_salva in virtudes_final else "Ardiloso"
    )

    if "arsenal" in data:
        st.session_state["arsenal"] = data["arsenal"].copy()
    return data


# ===============================
# INICIALIZAÇÃO DO SESSION STATE
# ===============================
chaves = [
    "nome", "titulo", "afiliacao", "origem",
    "raca", "versao",
    "vida_maxima", "vida_atual",
    "proficiencias", "estilo_luta",
    "historia", "aparencia", "anotacoes"
]

if "imagem_personagem" not in st.session_state:
    st.session_state["imagem_personagem"] = None

if "anotacoes" not in st.session_state:
    st.session_state["anotacoes"] = ""

if "raca" not in st.session_state:
    st.session_state["raca"] = ""

if "versao" not in st.session_state:
    st.session_state["versao"] = "V1"

if "subatributos" not in st.session_state:
    st.session_state["subatributos"] = {
        "forca": 0,
        "intelecto": 0,
        "resistencia": 0,
        "velocidade": 0,
        "elemental": 0,
        "ma": 0,
        "vontade": 0
    }

for key, default in {
    "passivas": [],
    "habilidades": [],
    "ataques": [],
    "modos": [],
    "arsenal": []
}.items():
    if key not in st.session_state:
        st.session_state[key] = default.copy()

if "virtudes" not in st.session_state:
    st.session_state["virtudes"] = criar_virtudes_padrao()
else:
    # Normaliza fichas já carregadas na sessão para a estrutura atual.
    _virtudes_atualizadas = criar_virtudes_padrao()
    for _nome, _dados in st.session_state["virtudes"].items():
        _nome_novo = ALIASES_VIRTUDES.get(_nome, _nome)
        if _nome_novo in _virtudes_atualizadas:
            _virtudes_atualizadas[_nome_novo]["habilidades"] = _dados.get("habilidades", []).copy()
            _haki_salvo = _dados.get("haki", {})
            for _trilha in TRILHAS_HAKI:
                _virtudes_atualizadas[_nome_novo]["haki"][_trilha] = list(_haki_salvo.get(_trilha, []))
    st.session_state["virtudes"] = _virtudes_atualizadas

if "virtude_selecionada" not in st.session_state:
    st.session_state["virtude_selecionada"] = "Ardiloso"

for haki in ["haki_armamento", "haki_observacao", "haki_conquistador"]:
    if haki not in st.session_state:
        st.session_state[haki] = "Nenhum"

if "vida_maxima" not in st.session_state or not isinstance(st.session_state["vida_maxima"], int):
    st.session_state["vida_maxima"] = 100

if "vida_atual" not in st.session_state or not isinstance(st.session_state["vida_atual"], int):
    st.session_state["vida_atual"] = 100


# ===============================
# SIDEBAR — GERENCIAR FICHA
# ===============================
st.sidebar.header("Gerenciar Ficha")
upload = st.sidebar.file_uploader("Carregar Ficha (.json)", type="json")

if upload is not None:
    # O Streamlit reexecuta o script a cada interação. Este hash impede
    # que a mesma ficha seja recarregada e sobrescreva as edições a cada rerun.
    hash_upload = hashlib.sha256(upload.getvalue()).hexdigest()

    if st.session_state.get("_ultima_ficha_carregada_hash") != hash_upload:
        try:
            carregar_ficha(upload)
            st.session_state["_ultima_ficha_carregada_hash"] = hash_upload
            st.sidebar.success("Ficha carregada com sucesso! Os campos foram atualizados.")
        except Exception as e:
            st.sidebar.error(f"Erro ao carregar ficha: {e}")


# ===============================
# PAINEL PRINCIPAL DA FICHA
# ===============================

colA, colB, colC = st.columns([1.2, 1.4, 1.4])

# IDENTIDADE
with colA:
    with st.container(border=True):
        st.subheader("Identidade")
        col_img, col_info = st.columns([1, 2])

        #Imagem
        with col_img:
            if st.session_state.get("imagem_personagem"):
                st.markdown('<div class="avatar-img">', unsafe_allow_html=True)
                st.image(st.session_state["imagem_personagem"], width=120)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown("### 👤")
        
            if st.button("Imagem"):
                st.session_state["mostrar_upload"] = True
        
            if st.session_state.get("mostrar_upload"):
                imagem = st.file_uploader(
                    "",
                    type=["png", "jpg", "jpeg", "webp"],
                    key="upload_imagem"
                )
        
                if imagem:
                    st.session_state["imagem_personagem"] = imagem
                    st.session_state["mostrar_upload"] = False

        #Info
        with col_info:
            st.text_input("Nome", key="nome")
            st.text_input("Título", key="titulo")
            st.text_input("Afiliação", key="afiliacao")
            st.text_input("Origem", key="origem")

# ===============================
# RAÇAS
# ===============================
st.header("Raça")

racas = {
    "Humano": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Tribo (Braço/Perna Longos)": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Tontata": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Homem-Peixe": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Nativo do Céu": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Oni": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Sereiano": {
        "V1": "",
        "V2": "",
        "V3": "",
        "Fraqueza": ""
    },

    "Mink": {
        "V1": "",
        "V2": "",
        "V3": "+",
    },

    "Gigante": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Lunariano": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Bucaneiro": {
        "V1": "",
        "V2": "",
        "V3": "",
    },

    "Híbrido": {
        "V1": "",
        "V2": "",
        "V3": ""
    }
}

    
st.markdown("---")

with st.container(border=True):
    st.subheader("Raça")

    col1, col2 = st.columns(2)

    with col1:
        raca_keys = list(racas.keys())

        raca = st.selectbox(
            "Raça",
            raca_keys,
            index=raca_keys.index(st.session_state["raca"])
            if st.session_state.get("raca") in raca_keys
            else 0,
            key="raca_select"
        )

    with col2:
        versoes = ["V1", "V2", "V3"]

        versao = st.selectbox(
            "Versão da Raça",
            versoes,
            index=versoes.index(st.session_state["versao"])
            if st.session_state.get("versao") in versoes
            else 0,
            key="versao_raca_select"
        )

    
    st.session_state["raca"] = raca
    st.session_state["versao"] = versao

    # ===============================
    # HÍBRIDO
    # ===============================

    if raca == "Híbrido":
        racas_base = [r for r in racas.keys() if r != "Híbrido"]
    
        colH1, colH2 = st.columns(2)
    
        with colH1:
            raca1 = st.selectbox(
                "Raça Primária",
                racas_base,
                index=racas_base.index(
                    st.session_state.get(
                        "hibrido_raca_primaria",
                        racas_base[0]
                    )
                ) if st.session_state.get(
                    "hibrido_raca_primaria"
                ) in racas_base else 0,
                key="hibrido_raca_primaria"
            )
    
            versao1 = st.selectbox(
                "Versão da Raça Primária",
                ["V1", "V2"],
                index=["V1", "V2"].index(
                    st.session_state.get(
                        "hibrido_versao_primaria",
                        "V1"
                    )
                ),
                key="hibrido_versao_primaria"
            )
    
        with colH2:
            racas_secundarias = [
                r for r in racas_base if r != raca1
            ]
    
            raca2 = st.selectbox(
                "Raça Secundária",
                racas_secundarias,
                index=racas_secundarias.index(
                    st.session_state.get(
                        "hibrido_raca_secundaria",
                        racas_secundarias[0]
                    )
                ) if st.session_state.get(
                    "hibrido_raca_secundaria"
                ) in racas_secundarias else 0,
                key="hibrido_raca_secundaria"
            )
    
            versao2 = st.selectbox(
                "Versão da Raça Secundária",
                ["V1", "V2"],
                index=["V1", "V2"].index(
                    st.session_state.get(
                        "hibrido_versao_secundaria",
                        "V1"
                    )
                ),
                key="hibrido_versao_secundaria"
            )
    
        st.info(
            f"**Primária:** {raca1} ({versao1})\n\n"
            f"**Secundária:** {raca2} ({versao2})"
        )

#VIDA + SUBATRIBUTOS
with colB:
    with st.container(border=True):
        st.subheader("Vida")

        vida_maxima = st.number_input(
            "Vida Máxima",
            min_value=1,
            step=10,
            value=st.session_state.get("vida_maxima", 100),
            key="vida_maxima"
        )

        vida_atual = st.number_input(
            "Vida Atual",
            min_value=0,
            max_value=st.session_state["vida_maxima"],
            value=min(
                st.session_state.get("vida_atual", vida_maxima),
                st.session_state["vida_maxima"]
            ),
            key="vida_atual"
        )

    for k, v in st.session_state["subatributos"].items():
        if f"sub_{k}" not in st.session_state:
            st.session_state[f"sub_{k}"] = v
      
    with st.container(border=True):
        st.subheader("Subatributos")

        sa = st.session_state["subatributos"]
        c1, c2, c3 = st.columns(3)
        with c1:
            st.number_input("Força", min_value=0, step=1, key="sub_forca")
            st.number_input("Intelecto", min_value=0, step=1, key="sub_intelecto")
        with c2:
            st.number_input("Resistência", min_value=0, step=1, key="sub_resistencia")
            st.number_input("Velocidade", min_value=0, step=1, key="sub_velocidade")
        with c3:
            st.number_input("Elemento", min_value=0, step=1, key="sub_elemental")
            st.number_input("M.A", min_value=0, step=1, key="sub_ma")
            st.number_input("Vontade", min_value=0, step=1, key="sub_vontade")

if "sub_forca" in st.session_state:
    st.session_state["subatributos"]["forca"] = st.session_state["sub_forca"]

if "sub_intelecto" in st.session_state:
    st.session_state["subatributos"]["intelecto"] = st.session_state["sub_intelecto"]

if "sub_resistencia" in st.session_state:
    st.session_state["subatributos"]["resistencia"] = st.session_state["sub_resistencia"]

if "sub_velocidade" in st.session_state:
    st.session_state["subatributos"]["velocidade"] = st.session_state["sub_velocidade"]

if "sub_elemental" in st.session_state:
    st.session_state["subatributos"]["elemental"] = st.session_state["sub_elemental"]

if "sub_ma" in st.session_state:
    st.session_state["subatributos"]["ma"] = st.session_state["sub_ma"]

if "sub_vontade" in st.session_state:
    st.session_state["subatributos"]["vontade"] = st.session_state["sub_vontade"]

# HAKI
with colC:
    with st.container(border=True):
        st.subheader("Haki")
    
        st.selectbox(
            "Haki do Armamento",
            ["Nenhum", "V1", "V2", "V3", "V4", "V5"],
            key="haki_armamento"
        )
    
        st.selectbox(
            "Haki da Observação",
            ["Nenhum", "V1", "V2", "V3", "V4", "V5"],
            key="haki_observacao"
        )
    
        st.selectbox(
            "Haki do Conquistador/Rei",
            ["Nenhum", "V1", "V2", "V3", "V4", "V5"],
            key="haki_conquistador"
        )
        with st.container(border=True):
            st.subheader("Anotações")
    
            st.text_area(
                "Anotações de Combate / Observações",
                key="anotacoes",
                height=180
            )

#APTIDÕES
st.markdown("---")
st.header("Habilidades do Personagem")

tab_passivas, tab_habilidades, tab_ataques, tab_modos, tab_virtude = st.tabs(
    ["Passivas", "Habilidades", "Ataques", "Modos", "Virtude"]
)

# ===============================
# PASSIVAS
# ===============================

def adicionar_passiva():
    nome = st.session_state["nova_passiva_nome"]
    desc = st.session_state["nova_passiva_desc"]

    if nome.strip():
        st.session_state["passivas"].append({
            "nome": nome,
            "descricao": desc
        })
        st.session_state["nova_passiva_nome"] = ""
        st.session_state["nova_passiva_desc"] = ""

with tab_passivas:
    st.subheader("Passivas")

    with st.expander("➕ Nova Passiva"):
        st.text_input("Nome", key="nova_passiva_nome")
        st.text_area("Descrição", key="nova_passiva_desc", height=120)

        st.button("Adicionar Passiva", on_click=adicionar_passiva)

    for i, p in enumerate(st.session_state["passivas"]):
        with st.expander(p["nome"]):

            key_nome = f"edit_passiva_nome_{i}"
            key_desc = f"edit_passiva_desc_{i}"

            if key_nome not in st.session_state:
                st.session_state[key_nome] = p["nome"]

            if key_desc not in st.session_state:
                st.session_state[key_desc] = p["descricao"]

            st.text_input("Nome", key=key_nome)
            st.text_area("Descrição", key=key_desc, height=120)

            col1, col2 = st.columns(2)

            with col1:
                if st.button("💾 Salvar", key=f"save_passiva_{i}"):
                    st.session_state["passivas"][i] = {
                        "nome": st.session_state[key_nome],
                        "descricao": st.session_state[key_desc]
                    }
                    st.rerun()

            with col2:
                if st.button("🗑 Remover", key=f"del_passiva_{i}"):
                    st.session_state["passivas"].pop(i)
                    st.rerun()

# ===============================
# HABILIDADES
# ===============================

def adicionar_habilidade():
    nome = st.session_state["nova_hab_nome"]
    desc = st.session_state["nova_hab_desc"]

    if nome.strip():
        st.session_state["habilidades"].append({
            "nome": nome,
            "descricao": desc
        })
        st.session_state["nova_hab_nome"] = ""
        st.session_state["nova_hab_desc"] = ""

with tab_habilidades:
    st.subheader("Habilidades")

    with st.expander("➕ Nova Habilidade"):
        st.text_input("Nome", key="nova_hab_nome")
        st.text_area("Descrição", key="nova_hab_desc", height=120)

        st.button("Adicionar Habilidade", on_click=adicionar_habilidade)

    for i, h in enumerate(st.session_state["habilidades"]):
        with st.expander(h["nome"]):

            key_nome = f"edit_hab_nome_{i}"
            key_desc = f"edit_hab_desc_{i}"

            if key_nome not in st.session_state:
                st.session_state[key_nome] = h["nome"]

            if key_desc not in st.session_state:
                st.session_state[key_desc] = h["descricao"]

            st.text_input("Nome", key=key_nome)
            st.text_area("Descrição", key=key_desc, height=120)

            col1, col2 = st.columns(2)

            with col1:
                if st.button("💾 Salvar", key=f"save_hab_{i}"):
                    st.session_state["habilidades"][i] = {
                        "nome": st.session_state[key_nome],
                        "descricao": st.session_state[key_desc]
                    }
                    st.rerun()

            with col2:
                if st.button("🗑 Remover", key=f"del_hab_{i}"):
                    st.session_state["habilidades"].pop(i)
                    st.rerun()
# ===============================
# ATAQUES
# ===============================

def adicionar_ataque():
    nome = st.session_state["novo_atk_nome"]
    bonus = st.session_state["novo_atk_bonus"]
    tipo = st.session_state["novo_atk_tipo"]
    desc = st.session_state["novo_atk_desc"]

    if nome.strip():
        st.session_state["ataques"].append({
            "nome": nome,
            "bonus": bonus,
            "tipo": tipo,
            "descricao": desc
        })

        st.session_state["novo_atk_nome"] = ""
        st.session_state["novo_atk_bonus"] = ""
        st.session_state["novo_atk_tipo"] = ""
        st.session_state["novo_atk_desc"] = ""

with tab_ataques:
    st.subheader("Ataques")

    with st.expander("➕ Novo Ataque"):
        st.text_input("Nome", key="novo_atk_nome")
        st.text_input("Bônus", key="novo_atk_bonus")
        st.text_input("Tipo", key="novo_atk_tipo")
        st.text_area("Descrição", key="novo_atk_desc", height=120)

        st.button("Adicionar Ataque", on_click=adicionar_ataque)

    for i, a in enumerate(st.session_state["ataques"]):
        header = f"{a['nome']} | {a['bonus']} | {a['tipo']}"

        with st.expander(header):

            key_nome = f"edit_atk_nome_{i}"
            key_bonus = f"edit_atk_bonus_{i}"
            key_tipo = f"edit_atk_tipo_{i}"
            key_desc = f"edit_atk_desc_{i}"

            if key_nome not in st.session_state:
                st.session_state[key_nome] = a["nome"]

            if key_bonus not in st.session_state:
                st.session_state[key_bonus] = a["bonus"]

            if key_tipo not in st.session_state:
                st.session_state[key_tipo] = a["tipo"]

            if key_desc not in st.session_state:
                st.session_state[key_desc] = a["descricao"]

            st.text_input("Nome", key=key_nome)
            st.text_input("Bônus", key=key_bonus)
            st.text_input("Tipo", key=key_tipo)
            st.text_area("Descrição", key=key_desc, height=120)

            col1, col2 = st.columns(2)

            with col1:
                if st.button("💾 Salvar", key=f"save_atk_{i}"):
                    st.session_state["ataques"][i] = {
                        "nome": st.session_state[key_nome],
                        "bonus": st.session_state[key_bonus],
                        "tipo": st.session_state[key_tipo],
                        "descricao": st.session_state[key_desc]
                    }
                    st.rerun()

            with col2:
                if st.button("🗑 Remover", key=f"del_atk_{i}"):
                    st.session_state["ataques"].pop(i)
                    st.rerun()

# ===============================
# MODOS
# ===============================

def adicionar_modo():
    nome = st.session_state["novo_modo_nome"]
    cond = st.session_state["novo_modo_condicao"]
    efeito = st.session_state["novo_modo_efeito"]
    desc = st.session_state["novo_modo_desc"]

    if nome.strip():
        st.session_state["modos"].append({
            "nome": nome,
            "condicao": cond,
            "efeito": efeito,
            "descricao": desc
        })

        st.session_state["novo_modo_nome"] = ""
        st.session_state["novo_modo_condicao"] = ""
        st.session_state["novo_modo_efeito"] = ""
        st.session_state["novo_modo_desc"] = ""
        
with tab_modos:
    st.subheader("Modos")

    with st.expander("➕ Novo Modo"):
        st.text_input("Nome", key="novo_modo_nome")
        st.text_input("Condição", key="novo_modo_condicao")
        st.text_input("Efeito / Bônus", key="novo_modo_efeito")
        st.text_area("Descrição", key="novo_modo_desc", height=120)

        st.button(
            "Adicionar Modo",
            key="btn_add_modo",
            on_click=adicionar_modo
        )

    for i, m in enumerate(st.session_state["modos"]):
        with st.expander(m["nome"]):

            key_nome = f"edit_modo_nome_{i}"
            key_cond = f"edit_modo_cond_{i}"
            key_efeito = f"edit_modo_efeito_{i}"
            key_desc = f"edit_modo_desc_{i}"
        
            if key_nome not in st.session_state:
                st.session_state[key_nome] = m["nome"]
        
            if key_cond not in st.session_state:
                st.session_state[key_cond] = m["condicao"]
        
            if key_efeito not in st.session_state:
                st.session_state[key_efeito] = m["efeito"]
        
            if key_desc not in st.session_state:
                st.session_state[key_desc] = m["descricao"]
        
            st.text_input("Nome", key=key_nome)
            st.text_input("Condição", key=key_cond)
            st.text_input("Efeito", key=key_efeito)
            st.text_area("Descrição", key=key_desc, height=120)
        
            col1, col2 = st.columns(2)
        
            with col1:
                if st.button("💾 Salvar", key=f"save_modo_{i}"):
                    st.session_state["modos"][i] = {
                        "nome": st.session_state[key_nome],
                        "condicao": st.session_state[key_cond],
                        "efeito": st.session_state[key_efeito],
                        "descricao": st.session_state[key_desc]
                    }
                    st.rerun()
        
            with col2:
                if st.button("🗑 Remover", key=f"del_modo_{i}"):
                    st.session_state["modos"].pop(i)
                    st.rerun()

    # ===============================
    # ARSENAL
    # ===============================

# ===============================
# VIRTUDE E TRILHAS DE HAKI
# ===============================
with tab_virtude:
    st.subheader("Virtude")
    nomes_virtudes = list(TEXTOS_VIRTUDES.keys())
    if st.session_state.get("virtude_selecionada") not in nomes_virtudes:
        st.session_state["virtude_selecionada"] = nomes_virtudes[0]

    st.selectbox("Escolher Virtude", options=nomes_virtudes, key="virtude_selecionada")
    virtude_atual = st.session_state["virtude_selecionada"]
    dados_virtude = st.session_state["virtudes"].setdefault(virtude_atual, criar_virtudes_padrao()[virtude_atual].copy())
    dados_virtude.setdefault("haki", {trilha: [] for trilha in TRILHAS_HAKI})

    st.markdown(f"### {virtude_atual}")
    st.write(TEXTOS_VIRTUDES[virtude_atual]["descricao"])
    st.markdown("**Efeito da Virtude**")
    st.info(TEXTOS_VIRTUDES[virtude_atual]["efeito"])
    st.divider()

    tab_armamento, tab_visao, tab_rei = st.tabs(["Armamento", "Visão", "Rei"])
    for tab_haki, chave_trilha in [(tab_armamento, "armamento"), (tab_visao, "visao"), (tab_rei, "rei")]:
        with tab_haki:
            st.markdown(f"#### Trilha do {TRILHAS_HAKI[chave_trilha]}")
            opcoes = HAKI_CATALOGO.get(virtude_atual, {}).get(chave_trilha, [])
            selecionadas = dados_virtude["haki"].setdefault(chave_trilha, [])

            # Mantém apenas IDs válidos do catálogo, sem apagar outras trilhas.
            ids_disponiveis = [f"{chave_trilha}_{idx}" for idx in range(1, len(opcoes) + 1)]
            selecionadas[:] = [hid for hid in selecionadas if hid in ids_disponiveis]

            if not opcoes:
                st.warning("Não há habilidades cadastradas para esta trilha.")
            else:
                disponiveis = [hid for hid in ids_disponiveis if hid not in selecionadas]
                if disponiveis:
                    def rotulo_habilidade(habilidade_id):
                        numero = int(habilidade_id.rsplit("_", 1)[1])
                        return f"Habilidade {numero} — {opcoes[numero - 1]}"

                    escolha = st.selectbox(
                        "Catálogo de habilidades disponíveis",
                        options=disponiveis,
                        index=None,
                        placeholder="Selecione uma habilidade para adicionar...",
                        format_func=rotulo_habilidade,
                        key=f"catalogo_haki_{virtude_atual}_{chave_trilha}"
                    )
                    if st.button("➕ Adicionar habilidade", key=f"add_haki_{virtude_atual}_{chave_trilha}", disabled=escolha is None):
                        if escolha and escolha not in selecionadas:
                            selecionadas.append(escolha)
                        st.rerun()
                else:
                    st.success("Todas as habilidades deste catálogo já foram adicionadas.")

                st.divider()
                st.markdown("**Habilidades escolhidas**")
                if not selecionadas:
                    st.caption("Nenhuma habilidade adicionada ainda. Use o catálogo acima para escolher.")
                else:
                    for habilidade_id in list(selecionadas):
                        numero = int(habilidade_id.rsplit("_", 1)[1])
                        with st.container(border=True):
                            col_texto, col_remover = st.columns([8, 1])
                            with col_texto:
                                st.markdown(f"**Habilidade {numero}**")
                                st.write(opcoes[numero - 1])
                            with col_remover:
                                st.write("")
                                if st.button("🗑️", key=f"remove_haki_{virtude_atual}_{chave_trilha}_{numero}", help="Remover habilidade"):
                                    selecionadas.remove(habilidade_id)
                                    st.rerun()
                st.caption(f"{len(selecionadas)} de {len(opcoes)} habilidades adicionadas nesta trilha.")

    # Habilidades personalizadas antigas continuam disponíveis e não são apagadas.
    st.divider()
    st.markdown("#### Habilidades personalizadas")
    with st.expander("➕ Adicionar habilidade personalizada"):
        st.text_input("Nome da Habilidade", key="nova_virtude_hab_nome")
        st.text_area("Descrição", key="nova_virtude_hab_desc", height=100)
        if st.button("Adicionar Habilidade", key="btn_add_virtude_hab"):
            nome = st.session_state.get("nova_virtude_hab_nome", "").strip()
            if nome:
                dados_virtude.setdefault("habilidades", []).append({
                    "nome": nome,
                    "descricao": st.session_state.get("nova_virtude_hab_desc", "")
                })
                st.session_state["nova_virtude_hab_nome"] = ""
                st.session_state["nova_virtude_hab_desc"] = ""
                st.rerun()

    for i, habilidade in enumerate(dados_virtude.setdefault("habilidades", [])):
        with st.expander(habilidade.get("nome", "Habilidade personalizada")):
            k_nome = f"edit_virtude_{virtude_atual}_{i}_nome"
            k_desc = f"edit_virtude_{virtude_atual}_{i}_desc"
            st.text_input("Nome", value=habilidade.get("nome", ""), key=k_nome)
            st.text_area("Descrição", value=habilidade.get("descricao", ""), key=k_desc)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("💾 Salvar", key=f"save_virtude_{virtude_atual}_{i}"):
                    habilidade["nome"] = st.session_state[k_nome]
                    habilidade["descricao"] = st.session_state[k_desc]
                    st.rerun()
            with c2:
                if st.button("🗑 Remover", key=f"del_virtude_{virtude_atual}_{i}"):
                    dados_virtude["habilidades"].pop(i)
                    st.rerun()


GRAUS_ARSENAL = {
    4: {"bonus": 12, "ma": 10},
    3: {"bonus": 25, "ma": 30},
    2: {"bonus": 50, "ma": 50},
    1: {"bonus": 75, "ma": 100},
    "Especial": {"bonus": 100, "ma": 150},
}

BONUS_AMALDICOADA = 1.5

def calcular_arsenal(grau, amaldicoada):
    bonus = GRAUS_ARSENAL[grau]["bonus"]
    ma = GRAUS_ARSENAL[grau]["ma"]

    if amaldicoada:
        bonus = int(bonus * BONUS_AMALDICOADA)
        ma = int(ma * BONUS_AMALDICOADA)

    return bonus, ma

def add_arsenal():
    nome = st.session_state.get("novo_arsenal_nome", "").strip()
    tipo = st.session_state.get("novo_arsenal_tipo", "").strip()
    grau = st.session_state.get("novo_arsenal_grau", 4)
    amaldicoada = st.session_state.get("novo_arsenal_amaldicoada", False)
    despertada = st.session_state.get("novo_arsenal_despertada", False)
    habilidade = st.session_state.get("novo_arsenal_habilidade", "")
    descricao = st.session_state.get("novo_arsenal_desc", "")

    if not nome:
        return

    bonus, ma = calcular_arsenal(grau, amaldicoada)

    st.session_state["arsenal"].append({
        "nome": nome,
        "tipo": tipo,
        "grau": grau,
        "bonus": bonus,
        "ma_requerido": ma,
        "amaldicoada": amaldicoada,
        "despertada": despertada if grau == 1 else False,
        "habilidade_despertada": habilidade if despertada else "",
        "descricao": descricao
    })

    st.session_state["novo_arsenal_nome"] = ""
    st.session_state["novo_arsenal_tipo"] = ""
    st.session_state["novo_arsenal_desc"] = ""
    st.session_state["novo_arsenal_amaldicoada"] = False
    st.session_state["novo_arsenal_despertada"] = False
    st.session_state["novo_arsenal_habilidade"] = ""

    st.rerun()

st.markdown("---")
st.header("Arsenal")

with st.container(border=True):
    st.subheader("Equipamentos de Combate")

    with st.expander("➕ Novo Arsenal", expanded=True):

        st.text_input(
            "Nome do Arsenal",
            key="novo_arsenal_nome"
        )

        st.text_input(
            "Tipo (Espada, Arma de Fogo, etc)",
            key="novo_arsenal_tipo"
        )

        st.selectbox(
            "Grau do Arsenal",
            [4, 3, 2, 1, "Especial"],
            format_func=lambda g: f"Grau {g}",
            key="novo_arsenal_grau"
        )

        st.checkbox(
            "Arsenal Amaldiçoado (+50% bônus, +50% M.A.)",
            key="novo_arsenal_amaldicoada"
        )

        if st.session_state.get("novo_arsenal_grau") == 1:
            st.checkbox(
                "Grau 1 Despertado",
                key="novo_arsenal_despertada"
            )

            if st.session_state.get("novo_arsenal_despertada"):
                st.text_area(
                    "Habilidade Despertada do Arsenal",
                    height=100,
                    key="novo_arsenal_habilidade"
                )

        bonus, ma = calcular_arsenal(
            st.session_state.get("novo_arsenal_grau", 4),
            st.session_state.get("novo_arsenal_amaldicoada", False)
        )

        st.markdown(
            f"""
            **Bônus Total:** +{bonus}  
            **M.A. Requerido:** {ma}
            """
        )

        st.text_area(
            "Descrição Geral",
            height=120,
            key="novo_arsenal_desc"
        )

        st.button(
            "Adicionar Arsenal",
            on_click=add_arsenal
        )

if st.session_state["arsenal"]:
    st.subheader("Arsenais Equipados")

    for i, a in enumerate(st.session_state["arsenal"]):

        key_nome = f"edit_arsenal_nome_{i}"
        key_tipo = f"edit_arsenal_tipo_{i}"
        key_grau = f"edit_arsenal_grau_{i}"
        key_despertada = f"edit_arsenal_despertada_{i}"
        key_hab_despertada = f"edit_arsenal_hab_{i}"
        key_amald = f"edit_arsenal_amald_{i}"
        key_desc = f"edit_arsenal_desc_{i}"
    
        if key_nome not in st.session_state:
            st.session_state[key_nome] = a["nome"]
    
        if key_tipo not in st.session_state:
            st.session_state[key_tipo] = a["tipo"]
    
        if key_grau not in st.session_state:
            st.session_state[key_grau] = a["grau"]
    
        if key_amald not in st.session_state:
            st.session_state[key_amald] = a["amaldicoada"]

        if key_despertada not in st.session_state:
            st.session_state[key_despertada] = a.get("despertada", False)

        if key_hab_despertada not in st.session_state:
            st.session_state[key_hab_despertada] = a.get("habilidade_despertada", "")
    
        if key_desc not in st.session_state:
            st.session_state[key_desc] = a["descricao"]
    
        titulo = f"{st.session_state[key_nome]} | Grau {st.session_state[key_grau]}"

        with st.expander(titulo):
    
            st.text_input("Nome", key=key_nome)
            st.text_input("Tipo", key=key_tipo)
    
            st.selectbox(
                "Grau",
                [4, 3, 2, 1, "Especial"],
                key=key_grau
            )

            if st.session_state[key_grau] == 1:
                st.checkbox("Despertado", key=key_despertada)

            if st.session_state[key_despertada]:
                st.text_area(
                    "Habilidade Despertada",
                    key=key_hab_despertada,
                    height=100
                )
    
            st.checkbox("Amaldiçoado", key=key_amald)
    
            bonus, ma = calcular_arsenal(
                st.session_state[key_grau],
                st.session_state[key_amald]
            )
    
            st.markdown(f"**Bônus:** +{bonus} | **M.A.:** {ma}")
    
            st.text_area("Descrição", key=key_desc, height=120)
    
            col1, col2 = st.columns(2)
    
            with col1:
                if st.button("💾 Salvar", key=f"save_arsenal_{i}"):
                    st.session_state["arsenal"][i] = {
                        "nome": st.session_state[key_nome],
                        "tipo": st.session_state[key_tipo],
                        "grau": st.session_state[key_grau],
                        "bonus": bonus,
                        "ma_requerido": ma,
                        "amaldicoada": st.session_state[key_amald],
                        "despertada": st.session_state[key_despertada] if st.session_state[key_grau] == 1 else False,
                        "habilidade_despertada": st.session_state[key_hab_despertada] if st.session_state[key_despertada] else "",
                        "descricao": st.session_state[key_desc]
                    }
                    st.rerun()
    
            with col2:
                if st.button("🗑 Remover", key=f"del_arsenal_{i}"):
                    st.session_state["arsenal"].pop(i)
                    st.rerun()

# ===============================
# PROFICIÊNCIAS, ESTILO
# ===============================


st.header("Proficiências")
st.text_input(
    "Proficiências",
    key="proficiencias",
    placeholder="Ex: Atirador, Corpo-a-Corpo, Armas Brancas..."
)

st.header("Estilo de Luta")
st.text_area(
    "Estilo de Luta",
    key="estilo_luta",
    placeholder="Descreva o estilo de luta do personagem..."
)

# ===============================
# HISTÓRIA E APARÊNCIA
# ===============================

st.header("História e Aparência")

with st.container(border=True):
    st.text_area(
    "História",
    key="historia",
    height=220
)
    
    st.text_area(
    "Aparência",
    key="aparencia",
    height=150
)

# ===============================
# SALVAR FICHA
# ===============================
sa = st.session_state["subatributos"]

sa["forca"] = st.session_state.get("sub_forca", sa["forca"])
sa["intelecto"] = st.session_state.get("sub_intelecto", sa["intelecto"])
sa["resistencia"] = st.session_state.get("sub_resistencia", sa["resistencia"])
sa["velocidade"] = st.session_state.get("sub_velocidade", sa["velocidade"])
sa["elemental"] = st.session_state.get("sub_elemental", sa["elemental"])
sa["ma"] = st.session_state.get("sub_ma", sa["ma"])
sa["vontade"] = st.session_state.get("sub_vontade", sa["vontade"])

ficha_data = {
    "nome": st.session_state["nome"],
    "titulo": st.session_state["titulo"],
    "afiliacao": st.session_state["afiliacao"],
    "origem": st.session_state["origem"],
    "imagem": None,
    
    "raca": st.session_state["raca"],
    "versao": st.session_state["versao"],
    
    "hibrido_raca_primaria": st.session_state.get(
        "hibrido_raca_primaria",
        ""
    ),

    "hibrido_versao_primaria": st.session_state.get(
        "hibrido_versao_primaria",
        "V1"
    ),

"hibrido_raca_secundaria": st.session_state.get(
    "hibrido_raca_secundaria",
    ""
),

"hibrido_versao_secundaria": st.session_state.get(
    "hibrido_versao_secundaria",
    "V1"
),
    
    "vida_maxima": st.session_state["vida_maxima"],
    "vida_atual": st.session_state["vida_atual"],
    "subatributos": st.session_state["subatributos"],
    
    "haki_armamento": st.session_state["haki_armamento"],
    "haki_observacao": st.session_state["haki_observacao"],
    "haki_conquistador": st.session_state["haki_conquistador"],
    "anotacoes": st.session_state["anotacoes"],

    "proficiencias": st.session_state["proficiencias"],
    "estilo_luta": st.session_state["estilo_luta"],

    "historia": st.session_state["historia"],
    "aparencia": st.session_state["aparencia"],

    "passivas": st.session_state["passivas"],
    "habilidades": st.session_state["habilidades"],
    "ataques": st.session_state["ataques"],
    "modos": st.session_state["modos"],
    "virtude_selecionada": st.session_state["virtude_selecionada"],
    "virtudes": st.session_state["virtudes"],

    "arsenal": st.session_state["arsenal"]
}

if st.session_state.get("imagem_personagem"):
    ficha_data["imagem"] = st.session_state["imagem_personagem"].getvalue().decode("latin1")


st.markdown("---")
salvar_ficha(ficha_data)
st.caption("Versão 5.0 — Ficha Interativa de Personagem | OnePica RPG")
