```json
{
  "phase": 1,
  "title": "Estrutura MVC & Application Factory",
  "locked_decision": "Arquitetura MVC explícita: models/ (dados), views/ (templates Jinja), controllers/ (rotas/lógica). Factory pattern obrigatório.",
  "description": "Criar árvore de diretórios MVC, Application Factory com injeção lazy de extensões, e carregamento de locale pt-AO.",
  "key_files": ["app/__init__.py", "run.py", "app/locale/pt_AO.json"],
  "validation_criteria": "python run.py inicia sem traceback; GET / retorna 200 com texto em pt-AO; extensões só inicializadas dentro de create_app().",
  "copilot_prompt": "Gera estrutura MVC: app/models/, app/views/, app/controllers/, app/services/, app/middleware/, app/locale/. Em app/__init__.py, cria create_app(config_class) que: instancia Flask, carrega config, inicializa db=SQLAlchemy(), jwt=JWTManager(), csrf=CSRFProtect(), login_manager=LoginManager(), regista blueprints (auth, public, cart, admin, cms), configura BABEL_DEFAULT_LOCALE='pt_AO' e carrega app/locale/pt_AO.json com labels. Em run.py, app.run(host='0.0.0.0', port=5000, debug=True). Usa imports absolutos.",
  "risk_mitigation": "Nunca inicializar extensões fora da factory. Garantir que locale é carregado antes de registar blueprints. Usar imports absolutos para evitar circular dependencies."
}
```

```json
{
  "phase": 2,
  "title": "Configuração, Locale & CMS Settings",
  "locked_decision": "Config-driven via classes. Locale pt-AO obrigatório. SiteSettings em DB para conteúdo editável in-app.",
  "description": "Definir classes de configuração, carregar .env, validar chaves, e criar modelo SiteSettings para gestão in-app de logo, labels e textos.",
  "key_files": ["app/config.py", ".env.example", "app/models/site_settings.py", "app/locale/pt_AO.json"],
  "validation_criteria": "os.environ.get() retorna valores esperados; fallbacks funcionam; SiteSettings tem campos para logo_url, site_name, primary_color, whatsapp_number, labels_json.",
  "copilot_prompt": "Gera app/config.py com BaseConfig (SECRET_KEY=os.environ.get('SECRET_KEY', os.urandom(32)), SQLALCHEMY_DATABASE_URI=os.environ.get('DB_URI', 'sqlite:///instance/dev.db'), JWT_ACCESS_TOKEN_EXPIRES=timedelta(minutes=15), JWT_REFRESH_TOKEN_EXPIRES=timedelta(days=7), BABEL_DEFAULT_LOCALE='pt_AO'). Cria app/models/site_settings.py com SiteSettings(id, key, value, type[str/int/color/json], locale default='pt_AO', updated_at). Inclui método static get_setting(key, locale='pt_AO') que consulta DB ou cache. Gera app/locale/pt_AO.json com labels base: {'login': 'Iniciar sessão', 'register': 'Criar conta', 'cart': 'Carrinho', 'checkout': 'Finalizar compra'}.",
  "risk_mitigation": "Forçar falha rápida se SECRET_KEY ou DB_URI ausentes em prod. SiteSettings deve ter índice único em (key, locale). Cache em memória para leituras frequentes."
}
```

```json
{
  "phase": 3,
  "label": "Modelos de Dados (SQLAlchemy) + CMS Content",
  "locked_decision": "Modelos isolados por ficheiro. CMSContent para labels editáveis. Hash via werkzeug. Timestamps obrigatórios.",
  "description": "Definir entidades User, Product, CartItem, Order, CMSContent com campos, constraints, e métodos de segurança.",
  "key_files": ["app/models/user.py", "app/models/product.py", "app/models/cart_item.py", "app/models/order.py", "app/models/cms_content.py", "app/models/__init__.py"],
  "validation_criteria": "db.create_all() gera tabelas sem erros; FKs e índices criados; CMSContent permite CRUD de labels in-app.",
  "copilot_prompt": "Gera modelos Flask-SQLAlchemy: user.py (id, email, password_hash, role[admin/seller/buyer], is_verified, created_at), product.py (id, seller_id FK, name, description, price Float, stock Integer default=0, image_url, category, status[draft/active], created_at), cart_item.py (id, user_id FK, product_id FK, quantity), order.py (id, buyer_id FK, seller_id FK, total_kwanza Float, whatsapp_payload Text, status[pending/paid/shipped/delivered/cancelled], created_at), cms_content.py (id, key unique, value Text, type[str/int/bool/json/image], locale default='pt_AO', updated_by FK User, updated_at). Usa db.relationship com back_populates, set_password()/check_password() via werkzeug.security, __repr__, created_at default=datetime.utcnow. Em models/__init__.py, importa todos e expõe db=SQLAlchemy().",
  "risk_mitigation": "CMSContent.key deve ser único por locale. Validar type para garantir que value é parseável. Usar Text para valores longos. Indexar (key, locale) para consultas rápidas."
}
```

```json
{
  "phase": 4,
  "title": "Camada de Repositórios (DAO) + CMS Queries",
  "locked_decision": "Rotas nunca tocam db.session diretamente. Repositórios abstraem persistência. CMS tem repo dedicado.",
  "description": "Abstrair acesso a dados com padrão Repository. CRUD genérico + métodos específicos. CMSContentRepository para labels.",
  "key_files": ["app/repositories/base_repository.py", "app/repositories/product_repository.py", "app/repositories/cms_repository.py", "app/repositories/__init__.py"],
  "validation_criteria": "CRUD via repos retorna entidades; commit/rollback explícitos; CMSRepository.get_label(key, locale) retorna valor com fallback para pt_AO.",
  "copilot_prompt": "Gera app/repositories/base_repository.py com BaseRepository: __init__(self, model, session), get_by_id, get_all(page, per_page), add, update, delete, commit, rollback. Em cms_repository.py, herda BaseRepository e adiciona get_label(key, locale='pt_AO') que tenta locale específico, fallback para 'pt_AO', depois para valor default. Adiciona update_label(key, locale, new_value, updated_by). Usa db.session.execute para queries raw quando necessário. Mantém imports absolutos.",
  "risk_mitigation": "CMSRepository deve validar que key existe antes de update. Cache em memória (lru_cache) para leituras frequentes de labels. Invalidar cache após update."
}
```

```json
{
  "phase": 5,
  "title": "Serviços Stateless: Auth, CMS, WhatsApp",
  "locked_decision": "Serviços stateless, testáveis, injetam repos via construtor. Zero imports de Flask/request.",
  "description": "Implementar lógica pura: JWT tokens, gestão de CMS content, validação de stock, payload WhatsApp.",
  "key_files": ["app/services/auth_service.py", "app/services/cms_service.py", "app/services/order_service.py", "app/services/whatsapp_service.py"],
  "validation_criteria": "AuthService gera access_token (15min) e refresh_token (7d); CMSService atualiza labels in-app; WhatsAppService codifica URL com urllib.parse.quote.",
  "copilot_prompt": "Gera app/services/auth_service.py com AuthService: __init__(jwt_manager), create_tokens(user) retorna {'access_token': ..., 'refresh_token': ..., 'expires_in': 900}. App/services/cms_service.py com CMSService: __init__(cms_repo), get_label(key, locale), update_label(key, locale, value, updated_by) valida permissões. OrderService usa UPDATE atómico para reserva de stock. WhatsAppService.format_payload(order, wa_number) retorna f'https://wa.me/{wa_number}?text={urllib.parse.quote(msg)}'. Injeta repos via construtor. Zero Flask imports.",
  "risk_mitigation": "JWT tokens devem usar algoritmo HS256 e secret do config. CMSService deve validar que updated_by é admin. WhatsAppService deve validar wa_number antes de formatar URL."
}
```

```json
{
  "phase": 6,
  "title": "Controllers de Autenticação: OAuth + JWT + Interno",
  "locked_decision": "OAuth Google/Facebook + registo interno. Tokens httpOnly cookies. Refresh rotation com revogação.",
  "description": "Implementar login social (Google/Facebook), registo interno, emissão de JWT access/refresh, e endpoint de refresh.",
  "key_files": ["app/controllers/auth_controller.py", "app/views/auth/login.html", "app/views/auth/register.html"],
  "validation_criteria": "Fluxo OAuth redireciona corretamente; login interno emite cookies httpOnly; /auth/refresh renova tokens e revoga antigo.",
  "copilot_prompt": "Gera app/controllers/auth_controller.py com Blueprint 'auth', url_prefix='/auth'. Rotas: /login (GET/POST interno), /register (GET/POST), /oauth/google (inicia flow com state token), /oauth/google/callback (valida state, cria/retorna User, emite tokens), /oauth/facebook (idem), /refresh (POST, valida refresh_token, revoga antigo, emite novo par), /logout (revoga tokens). Usa requests para OAuth flow (sem flask-dance para manter leve). Cookies: httpOnly=True, Secure=False (dev), SameSite=Lax, max_age para refresh (7d). Templates em app/views/auth/ com labels via {{ _('login') }} ou {{ cms_label('login') }}.",
  "risk_mitigation": "Validar state token em OAuth callbacks para prevenir CSRF. Hashar passwords antes de salvar. Revogar refresh tokens usados para prevenir replay attacks. Nunca expor tokens em URL ou localStorage."
}
```

```json
{
  "phase": 7,
  "title": "Middleware: RBAC, CMS Injector, Rate Limit",
  "locked_decision": "RBAC via decorator. CMS settings injetadas em todos os templates. Rate limit manual para dev.",
  "description": "Implementar decorators @role_required, @permission_required, context processor para CMS settings, e rate limiter básico.",
  "key_files": ["app/middleware/auth_middleware.py", "app/middleware/cms_injector.py", "app/middleware/rate_limiter.py"],
  "validation_criteria": "@admin_required bloqueia não-admins; templates recebem site_settings e cms_labels automaticamente; limiter bloqueia >10 req/min por IP em dev.",
  "copilot_prompt": "Gera app/middleware/auth_middleware.py com @role_required(*roles) e @permission_required(*perms) que leem JWT do cookie, validam expiração, fazem check no DB para role/perms, retornam 403 se falhar. app/middleware/cms_injector.py com context_processor inject_cms() que retorna {'site_settings': SiteSettings.get_all_as_dict(), 'cms_label': lambda key: CMSRepository.get_label(key)} para templates. app/middleware/rate_limiter.py com @rate_limit(max_calls=10, period=60) usando dict {ip: [timestamps]} em memória para dev. Em app/__init__.py, regista context_processor e inicializa CSRFProtect(app).",
  "risk_mitigation": "CMS injector deve ter fallback se DB não estiver disponível (usar locale JSON). Rate limiter é dev-only; documentar substituição por Flask-Limiter + Redis em prod. Nunca confiar apenas em client-side validation."
}
```

```json
{
  "phase": 8,
  "title": "Controllers Públicos: Catálogo, Produto, Loja",
  "locked_decision": "Apenas @bp.route. Zero @app.route em ficheiros modulares. Labels via cms_label() em templates.",
  "description": "Registar blueprints public com rotas para catálogo, produto, loja, e busca, usando CMS labels em templates.",
  "key_files": ["app/controllers/public_controller.py", "app/views/public/catalog.html", "app/views/public/product.html"],
  "validation_criteria": "/, /catalogo, /produto/<slug>, /loja/<id> respondem 200; templates usam {{ cms_label('key') }}; filtros via GET params funcionam.",
  "copilot_prompt": "Gera app/controllers/public_controller.py com Blueprint 'public', url_prefix='/'. Rotas: / (home com destaques), /catalogo (lista produtos com paginação e filtros category, price_min, price_max, q), /produto/<slug> (detalhe produto), /loja/<int:seller_id> (página do vendedor). Usa ProductRepository.get_all com filters e paginate. Templates em app/views/public/ herdam base.html, usam {{ cms_label('product') }}, {{ site_settings.primary_color }}, e blocks Jinja. CSS puro em static/css/style.css com :root vars, grid, @media(max-width:768px).",
  "risk_mitigation": "Validar page > 0 e per_page <= 50. Sanitizar query params para evitar XSS. Usar repo.paginate() ou slice manual com count total. Não carregar imagens externas sem timeout."
}
```

```json
{
  "phase": 9,
  "title": "Controllers de Carrinho & Checkout WhatsApp",
  "locked_decision": "Session-based para MVP. Revalidar preços/stock no checkout. Checkout gera Order + redireciona para WhatsApp.",
  "description": "Adicionar/remover itens, cálculo de totais, formulário de checkout, criação de Order, redirecionamento para wa.me.",
  "key_files": ["app/controllers/cart_controller.py", "app/views/cart/view.html", "app/views/cart/checkout.html"],
  "validation_criteria": "Carrinho mantém estado após refresh; checkout cria Order.pending e redireciona para WhatsApp com texto encodeado; stock reduzido atómicamente.",
  "copilot_prompt": "Gera app/controllers/cart_controller.py com Blueprint 'cart', url_prefix='/carrinho'. Rotas: / (view), /adicionar (POST), /remover (POST), /checkout (GET/POST). Usa session['cart'] = {product_id: qty}. No checkout POST: valida form, chama OrderService.create_order() com reserva atómica de stock, depois WhatsAppService.format_payload(order, os.environ['WA_NUMBER']), redireciona 302 para https://wa.me/{num}?text={quote(msg)}. Templates usam {{ cms_label('cart') }}, {{ form.csrf_token }}, e validação client-side mínima. CSS herdado do base.",
  "risk_mitigation": "urllib.parse.quote é obrigatório para evitar URL injection. Revalidar preços e stock no checkout para evitar drift. Nunca expor DB_ID ou dados sensíveis na URL. Logging do payload gerado para auditoria."
}
```

```json
{
  "phase": 10,
  "title": "Controllers Admin: Dashboard, Produtos, Pedidos",
  "locked_decision": "@admin_required em todas as rotas admin. Status como enum-like string. Transações em updates críticos.",
  "description": "Gestão de produtos (CRUD), lista de pedidos, atualização de status, métricas básicas, e gestão de CMS content.",
  "key_files": ["app/controllers/admin_controller.py", "app/views/admin/dashboard.html", "app/views/admin/cms_editor.html"],
  "validation_criteria": "Admin cria/edita produtos; atualiza status de pedidos; edita labels e settings in-app; @admin_required bloqueia não-admins.",
  "copilot_prompt": "Gera app/controllers/admin_controller.py com Blueprint 'admin', url_prefix='/admin', todas as rotas com @login_required e @admin_required. Rotas: /dashboard (contadores), /produtos (CRUD com forms), /pedidos (lista, update status), /cms (lista labels, editor in-app para key/value/locale). Usa ProductRepository, OrderRepository, CMSRepository. Templates em app/views/admin/ com tabelas Jinja, forms de edição, botões de status, e editor de CMS com textarea para value. CSS herdado do base.",
  "risk_mitigation": "Transações em updates de status. Logar alterações críticas via audit log simples. Validar permissões em cada request. CMS editor deve validar que key não é reservada (ex: 'site_name'). Nunca permitir delete físico; usar status='inactive' ou soft delete."
}
```

```json
{
  "phase": 11,
  "title": "Views & Templates: MVC com CMS Injection",
  "locked_decision": "Zero frameworks CSS. Zero JS inline. Todos os labels via {{ cms_label('key') }} ou {{ _('key') }} fallback.",
  "description": "base.html com blocks, templates responsivos, variáveis CSS, e injeção automática de site_settings e cms_labels.",
  "key_files": ["app/views/base.html", "static/css/style.css", "app/views/**/*.html"],
  "validation_criteria": "Layout quebra graceful em mobile; CSS valida sem !important; todos os textos usam cms_label(); {{ form.csrf_token }} em todos os forms.",
  "copilot_prompt": "Gera app/views/base.html com <!DOCTYPE html>, <head> com meta viewport, link a static/css/style.css, <nav> com links condicionais (login/admin) e {{ site_settings.site_name }}, <main>{% block content %}{% endblock %}, <footer>. static/css/style.css com :root {--primary: {{ site_settings.primary_color }};}, grid para catálogo, flex para carrinho, @media(max-width:768px). Templates herdam base.html, usam {{ cms_label('login') }}, {{ form.hidden_tag() }}, flash messages. Zero JS inline, zero frameworks. Inclui macro {% macro cms_img(key, fallback) %} para imagens editáveis.",
  "risk_mitigation": "Usar especificidade nativa CSS, evitar !important. Testar em viewport mobile. Incluir {{ form.hidden_tag() }} em todos os forms para CSRF. Validar contraste de cores para acessibilidade básica. cms_img macro deve validar URL para prevenir XSS."
}
```

```json
{
  "phase": 12,
  "title": "Gestão de Mídia: Uploads In-App para Logo e Imagens",
  "locked_decision": "Uploads validados por tipo/tamanho. Armazenamento local para MVP. CMSContent.type='image' para referenciar.",
  "description": "Implementar upload de logo, imagens de produtos, e banners via admin, com validação e armazenamento em uploads/.",
  "key_files": ["app/controllers/media_controller.py", "app/utils/file_validator.py", "uploads/"],
  "validation_criteria": "Admin faz upload de logo via /admin/cms/media; ficheiro é validado, renomeado com uuid, salvo em uploads/, e CMSContent atualizado com nova URL.",
  "copilot_prompt": "Gera app/controllers/media_controller.py com Blueprint 'media', url_prefix='/admin/media', rotas: /upload (POST) para logo, banner, product_image. Usa werkzeug.utils.secure_filename, valida MIME via python-magic ou extensão, limita a 5MB, renomeia com uuid4 + ext, salva em uploads/<folder>/<hash>.ext. Atualiza CMSContent com key='site_logo', value='/uploads/...', type='image'. Gera app/utils/file_validator.py com allowed_file(filename, allowed_extensions) e validate_mime(file, allowed_mimes). Templates admin usam form enctype='multipart/form-data' e preview de imagem.",
  "risk_mitigation": "Validar MIME e extensão para prevenir upload de scripts. Usar secure_filename para evitar path traversal. Limitar tamanho para evitar DoS. Nunca executar ficheiros uploads/; servir via Flask send_file com mimetype explícito."
}
```

```json
{
  "phase": 13,
  "title": "Internacionalização: Locale pt-AO e Fallbacks",
  "locked_decision": "Todos os labels via CMSContent ou locale JSON. Fallback chain: CMS(locale) → CMS(pt_AO) → JSON(pt_AO) → hardcoded.",
  "description": "Implementar sistema de labels com prioridade: DB (locale específico) > DB (pt-AO) > JSON locale > hardcoded, para garantir pt-AO sempre.",
  "key_files": ["app/utils/i18n_helper.py", "app/locale/pt_AO.json", "app/models/cms_content.py"],
  "validation_criteria": "cms_label('checkout') retorna valor em pt-AO; se não existir em DB, fallback para JSON; se não existir, retorna key entre colchetes.",
  "copilot_prompt": "Gera app/utils/i18n_helper.py com função cms_label(key, locale='pt_AO') que: 1) tenta CMSContent.get(key, locale), 2) fallback para CMSContent.get(key, 'pt_AO'), 3) fallback para app/locale/pt_AO.json[key], 4) fallback para f'[{key}]'. Regista como Jinja global em app/__init__.py: app.jinja_env.globals['cms_label'] = cms_label. Gera app/locale/pt_AO.json com labels base em pt-AO: {'login': 'Iniciar sessão', 'register': 'Criar conta', 'cart': 'Carrinho', 'checkout': 'Finalizar compra', 'price': 'Preço', 'stock': 'Stock'}.",
  "risk_mitigation": "CMSContent deve ter índice único em (key, locale) para consultas rápidas. Cache em memória (lru_cache) para leituras frequentes. Invalidar cache após update de label. Nunca hardcoded strings em templates; sempre usar cms_label() ou _(''). "
}
```

```json
{
  "phase": 14,
  "title": "Hardening, Logs & Auditoria de CMS",
  "locked_decision": "Logging estruturado. Audit log para alterações de CMS. Sanitização de inputs. Handlers 4xx/5xx amigáveis.",
  "description": "Logging com RotatingFileHandler, audit log para CMS updates, sanitização de inputs, e error handlers com templates em pt-AO.",
  "key_files": ["app/middleware/error_handlers.py", "app/logs/app.log", "app/models/audit_log.py"],
  "validation_criteria": "Erros retornam templates amigáveis em pt-AO; logs gravam stack trace; alterações de CMS geram AuditLog entry; inputs maliciosos rejeitados.",
  "copilot_prompt": "Gera app/middleware/error_handlers.py com @app.errorhandler(404), @app.errorhandler(500) que retornam templates/views/errors/404.html, 500.html com {{ cms_label('error_404') }} + app.logger.error(). Configura RotatingFileHandler em app/__init__.py: maxBytes=10MB, backupCount=5, format JSON. Gera app/models/audit_log.py com AuditLog(id, actor_id FK, action, entity_type, entity_id, old_value, new_value, timestamp, ip, user_agent). Decorador @audit_cms_change em CMS update routes que grava AuditLog. app/utils/sanitizers.py com sanitize_input(text) que remove tags HTML.",
  "risk_mitigation": "Nunca expor traceback em prod. Rotação de logs para evitar disco cheio. Validar tamanho e tipo de uploads. Sanitizar todos os inputs de form antes de processar. AuditLog deve ser append-only; nunca permitir update/delete."
}
```

```json
{
  "phase": 15,
  "title": "Exposição em Rede Local & Validação Final pt-AO",
  "locked_decision": "Binding 0.0.0.0:5000 apenas para testes Wi-Fi. Checklist obrigatório com validação de locale e CMS.",
  "description": "Configurar run.py para host='0.0.0.0', checklist de teste Wi-Fi, verificação de fluxo completo em pt-AO, e documentação operativa.",
  "key_files": ["run.py", "CHECKLIST.md", ".env"],
  "validation_criteria": "Acesso via http://IP_LOCAL:5000 noutro dispositivo na mesma Wi-Fi; todos os textos em pt-AO; admin edita logo/labels e mudanças refletem em tempo real; fluxo completo testado.",
  "copilot_prompt": "Gera run.py com: from app import create_app; app = create_app(); if __name__ == '__main__': app.run(host='0.0.0.0', port=5000, debug=os.environ.get('FLASK_ENV')=='development'). Cria CHECKLIST.md com passos em pt-AO: 1) python -m venv venv && pip install -r requirements.txt, 2) cp .env.example .env e preencher SECRET_KEY, WA_NUMBER, 3) python -c 'from app import create_app, db; app=create_app(); app.app_context().push(); db.create_all()', 4) python run.py, 5) aceder via http://IP_LOCAL:5000 no telemóvel, 6) testar registo→catálogo→carrinho→checkout→WhatsApp→admin, 7) no admin, editar logo e um label, validar que muda em tempo real no frontend, 8) backup manual de instance/dev.db.",
  "risk_mitigation": "Firewall local ativo se rede partilhada. Backup periódico de dev.db e uploads/. Documentar migração para PostgreSQL: basta alterar DB_URI no .env. Nunca usar debug=True em ambiente exposto. Validar que CMS changes não quebram templates (try/except no cms_label)."
}
```