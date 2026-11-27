# Muda Imagem

Converta fotos para **1080 × 1920 pixels (9:16)**. Use o corte central para preencher o quadro ou mantenha a foto inteira com fundo desfocado ou barras coloridas. O app aplica a orientação EXIF antes de enquadrar a foto.

## Windows

Na execução do workflow **Build Windows** em [Actions](https://github.com/fabiobdalmeida/muda_imagem_9_16/actions/workflows/windows.yml), baixe o artefato `MudaImagem-Windows-x64` e extraia o ZIP. Execute `MudaImagem.exe` como app portátil ou `MudaImagem-Setup.exe` para instalar o app para o seu usuário e adicioná-lo ao menu Iniciar.

Na janela, selecione uma ou mais imagens ou uma pasta. Escolha o enquadramento e clique em **Converter**. Por padrão, o app usa fundo desfocado e salva as imagens na subpasta `output_images` da pasta de origem. Você pode escolher outro destino.

## Linha de comando

Com Python 3.10 ou superior, instale o pacote a partir da raiz do repositório:

```powershell
python -m pip install .
```

```powershell
muda-imagem input.jpg
muda-imagem "fotos da viagem" -o "fotos verticais" --mode blur
muda-imagem paisagem.jpg retrato.png -o verticais --mode pad --color "#243447"
```

| Modo | Resultado |
| --- | --- |
| `crop` (padrão do CLI) | Preenche o quadro com um corte central. |
| `blur` | Mantém a imagem inteira sobre uma cópia desfocada. |
| `pad` | Mantém a imagem inteira com barras coloridas. A cor padrão é preta. |

Sem argumentos, `muda-imagem` processa `input_images` e grava em `output_images` no diretório atual. Esse também é o comportamento de `python muda_imagem_9-16.py`. Para abrir a interface a partir do pacote instalado, rode `muda-imagem-gui` ou `python -m muda_imagem_9_16.gui`.

O app lê JPG, PNG, WebP, BMP, GIF e TIFF. JPG, PNG e WebP mantêm o formato. BMP, GIF e TIFF saem como PNG. Em arquivos com vários quadros ou páginas, só o primeiro é processado. Ao selecionar uma pasta, o app ignora subpastas e arquivos com extensões incompatíveis. Se o nome de saída já existir, o app acrescenta um número ao nome.

## Compilar o app Windows

Em um Windows x64, com Python e Inno Setup 6 instalados, rode na raiz do repositório:

```powershell
python -m pip install ".[windows-build]"
python -m unittest discover -s tests -v
.\scripts\build-windows.ps1
```

Os dois executáveis são gerados em `dist`. O GitHub Actions usa o mesmo script de build em pull requests para `main`, em pushes para `main` e em execuções manuais.

## Limpar as pastas de exemplo

`python clean_folders.py` apaga o conteúdo de `input_images` e `output_images`, incluindo as fotos de exemplo.

## Contribuições

Para sugerir uma mudança, abra uma issue ou envie um pull request.

## Licença

O repositório ainda não tem uma licença definida.
