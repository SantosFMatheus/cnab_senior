from flask import Flask, render_template_string, request, send_from_directory
from core.services.somador import CNABProcessor # O que fizemos antes
from core.services.separador import CNABSeparator 
import os

app = Flask(__name__)
# ... (configurações de pastas anteriores)

HTML_TELA = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>CNAB Senior Pro</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 p-8">
    <div class="max-w-4xl mx-auto bg-white p-6 rounded-lg shadow-md">
        <h1 class="text-2xl font-bold mb-4 text-blue-600">CNAB Senior Pro 🚀</h1>
        
        <form method="POST" enctype="multipart/form-data" class="space-y-4">
            <div class="border-2 border-dashed border-gray-300 p-6 text-center">
                <input type="file" name="file" class="mb-4">
                <div class="flex justify-center gap-4">
                    <button name="acao" value="somar" class="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600">Somar Duplicados</button>
                    <button name="acao" value="separar" class="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600">Separar Arquivos</button>
                </div>
            </div>
        </form>

        {% if dados %}
        <div class="mt-8">
            <h2 class="text-xl font-semibold mb-2">Resumo do Processamento</h2>
            <table class="min-w-full bg-white border">
                <thead>
                    <tr class="bg-gray-200 text-left">
                        <th class="p-2 border">Conta</th>
                        <th class="p-2 border">Valor (R$)</th>
                        <th class="p-2 border">Status</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in dados %}
                    <tr class="border-b">
                        <td class="p-2">{{ item.conta }}</td>
                        <td class="p-2">R$ {{ "%.2f"|format(item.valor) }}</td>
                        <td class="p-2 text-sm">{{ item.status }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    dados_tabela = None
    if request.method == 'POST':
        file = request.files.get('file')
        acao = request.form.get('acao')
        
        if file:
            path_in = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(path_in)
            
            if acao == 'somar':
                # Implementar retorno de lista no somador similar ao separador
                proc = CNABProcessor()
                res = proc.processar(path_in, app.config['OUTPUT_FOLDER'])
                # mock de dados para teste
                dados_tabela = [{"conta": "Exemplo", "valor": 0, "status": "Somado"}] 
            elif acao == 'separar':
                sep = CNABSeparator()
                arquivos, dados_tabela = sep.separar(path_in, app.config['OUTPUT_FOLDER'])
                
    return render_template_string(HTML_TELA, dados=dados_tabela)

if __name__ == '__main__':
    app.run(debug=True)