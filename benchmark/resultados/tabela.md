Tempos em segundos.

| Algoritmo | 1000 alea. | 1000 orde. | 1000 inve. | 10000 alea. | 10000 orde. | 10000 inve. | 50000 alea. | 50000 orde. | 50000 inve. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bubble | 0.231901 | 0.000246 | 0.156075 | 13.097868 | 0.002377 | 14.424196 | 357.578550 | 0.023083 | 418.264086 |
| selection | 0.091798 | 0.106883 | 0.095064 | 8.701449 | 8.443517 | 8.528413 | 265.578135 | 250.237427 | 248.092458 |
| insertion | 0.052216 | 0.000388 | 0.082650 | 4.436352 | 0.002901 | 8.099701 | 140.396612 | 0.016133 | 240.853819 |
| quick | 0.003824 | 0.001440 | 0.001485 | 0.032221 | 0.019177 | 0.019313 | 0.184597 | 0.124224 | 0.114326 |
| merge | 0.003763 | 0.002067 | 0.002462 | 0.043016 | 0.032609 | 0.038277 | 0.359813 | 0.188072 | 0.171546 |

Razão de crescimento (medido × teórico)

| Algoritmo | Cenário | n1 → n2 | Medido | Teórico (médio/pior) |
|---|---|---|---:|---:|
| bubble | aleatoria | 1000 → 10000 | 56.5x | 100.0x |
| bubble | aleatoria | 10000 → 50000 | 27.3x | 25.0x |
| bubble | ordenada | 1000 → 10000 | 9.7x | 100.0x |
| bubble | ordenada | 10000 → 50000 | 9.7x | 25.0x |
| bubble | inversa | 1000 → 10000 | 92.4x | 100.0x |
| bubble | inversa | 10000 → 50000 | 29.0x | 25.0x |
| selection | aleatoria | 1000 → 10000 | 94.8x | 100.0x |
| selection | aleatoria | 10000 → 50000 | 30.5x | 25.0x |
| selection | ordenada | 1000 → 10000 | 79.0x | 100.0x |
| selection | ordenada | 10000 → 50000 | 29.6x | 25.0x |
| selection | inversa | 1000 → 10000 | 89.7x | 100.0x |
| selection | inversa | 10000 → 50000 | 29.1x | 25.0x |
| insertion | aleatoria | 1000 → 10000 | 85.0x | 100.0x |
| insertion | aleatoria | 10000 → 50000 | 31.6x | 25.0x |
| insertion | ordenada | 1000 → 10000 | 7.5x | 100.0x |
| insertion | ordenada | 10000 → 50000 | 5.6x | 25.0x |
| insertion | inversa | 1000 → 10000 | 98.0x | 100.0x |
| insertion | inversa | 10000 → 50000 | 29.7x | 25.0x |
| quick | aleatoria | 1000 → 10000 | 8.4x | 13.3x |
| quick | aleatoria | 10000 → 50000 | 5.7x | 5.9x |
| quick | ordenada | 1000 → 10000 | 13.3x | 13.3x |
| quick | ordenada | 10000 → 50000 | 6.5x | 5.9x |
| quick | inversa | 1000 → 10000 | 13.0x | 13.3x |
| quick | inversa | 10000 → 50000 | 5.9x | 5.9x |
| merge | aleatoria | 1000 → 10000 | 11.4x | 13.3x |
| merge | aleatoria | 10000 → 50000 | 8.4x | 5.9x |
| merge | ordenada | 1000 → 10000 | 15.8x | 13.3x |
| merge | ordenada | 10000 → 50000 | 5.8x | 5.9x |
| merge | inversa | 1000 → 10000 | 15.5x | 13.3x |
| merge | inversa | 10000 → 50000 | 4.5x | 5.9x |
