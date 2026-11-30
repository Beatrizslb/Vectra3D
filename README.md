# Vectra3D

### Visão computacional, interação gestual e manipulação tridimensional.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0097A7?style=for-the-badge)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-orange?style=for-the-badge)

## Sobre o projeto

O **Vectra3D** é um projeto de visão computacional voltado à interação entre seres humanos e ambientes digitais por meio do reconhecimento de gestos das mãos em tempo real.

A proposta é desenvolver uma interface interativa que permita visualizar, movimentar e manipular objetos tridimensionais utilizando apenas uma webcam convencional, sem a necessidade de dispositivos físicos de controle.

Inspirado em interfaces futuristas, o projeto explora conceitos de inteligência artificial, computação gráfica, processamento de imagens e interação humano-computador.

## Objetivos

- Desenvolver uma interface gestual natural e intuitiva.
- Explorar técnicas de visão computacional em tempo real.
- Manipular objetos tridimensionais por meio de gestos.
- Reduzir a dependência de dispositivos tradicionais de interação.
- Investigar aplicações educacionais, científicas e tecnológicas.
- Criar uma arquitetura modular e expansível.

## Funcionalidades

### Rastreamento das mãos

- Detecção simultânea de até duas mãos.
- Identificação de 21 pontos de referência por mão.
- Representação visual das articulações.
- Reconhecimento de gestos em tempo real.
- Rastreamento utilizando webcam convencional.

### Interface interativa

- Menu radial animado.
- Cursor virtual controlado por gestos.
- Seleção de módulos por meio da pinça.
- Movimentação do menu principal.
- Suavização adaptativa dos movimentos.
- Monitoramento da taxa de quadros por segundo (FPS).

### Manipulação tridimensional

- Movimentação de objetos.
- Ampliação e redução com uma ou duas mãos.
- Reconhecimento adaptativo da abertura da pinça.
- Rotação nos eixos X, Y e Z.
- Transformações simultâneas com duas mãos.
- Projeção em perspectiva.
- Renderização de faces sólidas.
- Iluminação direcional e difusa.
- Ocultação de faces traseiras (Back-face Culling).
- Suavização das transformações.

## Gestos disponíveis

| Gesto | Ação |
|---|---|
| Mão aberta | Ativar o menu principal |
| Indicador estendido | Controlar o cursor |
| Pinça com polegar e indicador | Selecionar elementos |
| Pinça sobre o núcleo do menu | Movimentar o menu |
| Pinça sobre o objeto no modo AUTO | Agarrar o objeto |
| Deslocamento da mão no modo AUTO | Movimentar o objeto |
| Afastamento do polegar e indicador | Ampliar o objeto |
| Aproximação do polegar e indicador | Reduzir o objeto |
| Pinça no modo ROTATE | Rotacionar nos eixos X e Y |
| Pinça no modo ROLL | Rotacionar no eixo Z |
| Duas pinças simultâneas | Escala e rotação |
| Punho fechado | Fechar o menu ou retornar |

Os gestos de manipulação tridimensional ainda estão em processo de aprimoramento e calibração.

## Status do projeto

O Vectra3D encontra-se em desenvolvimento ativo.

Atualmente, o projeto possui um protótipo funcional de interação gestual e manipulação tridimensional. As próximas etapas serão direcionadas ao aprimoramento da experiência de interação, à expansão dos módulos e à integração de modelos 3D externos.

## Desenvolvedora

**Ana Beatriz**

Estudante de Ciência da Computação e Técnica em Informática.
