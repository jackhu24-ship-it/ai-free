;******************************************************************************
; Reset initial SFR & Clear RAM Data
;******************************************************************************
; Set Clock Register & WDT & LVD
;
		CLRWDT							; Clear WDT Register
		NOP
		NOP		
		NOP
		NOP
		BANKSEL		INTCON
		BCF		INTCON,GIE					; Disable all interrupt
		BCF		INTCON,PEIE
		NOP
		NOP
		NOP
		NOP
		
		Errorlevel	-302     					; Disable warning accessing register not in bank 0
			
		BANKSEL		OSCTUNE						;FOSC x 4
		BSF		OSCTUNE,PLLEN,0
;==============================================================================
; Set I/O Port & Pull up Register & Pin remapping Register+
		;========== Set PortA I/O Status
		BANKSEL		PORTA						; Bank0
		CLRF		PORTA						; Clear PortA Data
		BANKSEL		LATA
		CLRF		LATA
		BANKSEL		ANCON0
		MOVLW		B'00000000'
		MOVWF		ANCON0						; Set all PortA is Digital Port

		BANKSEL		TRISA						
		MOVLW		B'00000000'					
		MOVWF		TRISA						; PortA.0 ~ PortA.3 & PortA.5 is Output Port
		;========== Set PortB I/O Status
		BANKSEL		PORTB
		CLRF		PORTB						; Clear PortB Data
		BANKSEL		LATB
		CLRF		LATB
		BANKSEL		WPUB
		CLRF		WPUB
		BANKSEL		ANCON1
		MOVLW		B'00000000'
		MOVWF		ANCON1						; Set all PortB is Digital Port
		
		BANKSEL		TRISB						
		MOVLW		B'00110000'					; PortB.x is Output Port
		MOVWF		TRISB						; PortB.4 & PortB.5 is Input Port
		;========== Set PortC I/O Status		
		BANKSEL		PORTC
		CLRF		PORTC						; Clear PortC Data
		BANKSEL		LATC
		CLRF		LATC
		
		BANKSEL		TRISC						
		MOVLW		B'10000000'					; PortC.x is Output Port
		MOVWF		TRISC						; PortC.7 is input Port
;==============================================================================
; CAN_Bus Setting
		BANKSEL		CANCON						; 0xF6F
		MOVLW		B'10000000'
		MOVWF		CANCON						; Set Cnfiguration Mode
OP_Setting_TX_Mode_Repeat:
		BANKSEL		CANSTAT						; 0xF6E
		MOVF		CANSTAT,W
		Bank0
		MOVWF		OP_Mode
		BTFSS		OP_Mode,7
		GOTO		OP_Setting_TX_Mode_Repeat
		
		BANKSEL		CIOCON						; 0xF70
		MOVLW		B'00100000'	
		MOVWF		CIOCON						; Set Clock Use PLL = FOSC*4
		
		BANKSEL		ECANCON						; 0xF72
		MOVLW		B'00010000'
		MOVWF		ECANCON						; Set Mode0
		;==============================================================
		BANKSEL		BRGCON1						; Setting Can baud rate 500 KHz
		MOVLW		B'11000011'
		MOVWF		BRGCON1
		
		BANKSEL		BRGCON2
		MOVLW		B'10111010'
		MOVWF		BRGCON2
		
		BANKSEL		BRGCON3
		MOVLW		B'00000011'
		MOVWF		BRGCON3		

		;=============================================================
		; Set CAN TX0 ID = 0x300 (11 Bits) = Byte1
		BANKSEL		TXB0DLC
		MOVLW		B'00001000'					; Set Byte Lengh = 8
		MOVWF		TXB0DLC
		
		BANKSEL		TXB0SIDH
		MOVLW		B'01100000'
		MOVWF		TXB0SIDH					; Set ID = 0x300 
		BANKSEL		TXB0SIDL
		MOVLW		B'00000000'					; Set 11 Bits Mode
		MOVWF		TXB0SIDL
		BANKSEL		TXB0EIDH
		MOVLW		B'00000000'
		MOVWF		TXB0EIDH
		BANKSEL		TXB0EIDL
		MOVLW		B'00000000'
		MOVWF		TXB0EIDL
		
		BANKSEL		TXB0D0
		MOVLW		0x00
		MOVWF		TXB0D0
		BANKSEL		TXB0D1
		MOVLW		0x04						; 2WD Code
		MOVWF		TXB0D1
		BANKSEL		TXB0D2
		MOVLW		0x00
		MOVWF		TXB0D2
		BANKSEL		TXB0D3
		MOVLW		0x00
		MOVWF		TXB0D3
		BANKSEL		TXB0D4
		MOVLW		0x00
		MOVWF		TXB0D4
		BANKSEL		TXB0D5
		MOVLW		0x00
		MOVWF		TXB0D5
		BANKSEL		TXB0D6
		MOVLW		0x00						; 2WD RearLock Code
		MOVWF		TXB0D6
		BANKSEL		TXB0D7
		MOVLW		0x00
		MOVWF		TXB0D7

		;=============================================================
		; Set CAN TX1 Echo ID = 0x201 (11 Bits) for ZLG USBCAN Echo Reply
		BANKSEL		TXB1DLC
		MOVLW		B'00001000'					; Default Byte Length = 8
		MOVWF		TXB1DLC
		BANKSEL		TXB1SIDH
		MOVLW		EXT_CAN_ECHO_SIDH				; Set Echo TX ID = 0x201
		MOVWF		TXB1SIDH
		BANKSEL		TXB1SIDL
		MOVLW		EXT_CAN_ECHO_SIDL				; Set 11 Bits Standard Mode
		MOVWF		TXB1SIDL
		BANKSEL		TXB1EIDH
		CLRF		TXB1EIDH
		BANKSEL		TXB1EIDL
		CLRF		TXB1EIDL
		
		BANKSEL		CANCON						; 0xF6F
		MOVLW		B'00000000'
		MOVWF		CANCON						; Set Normal Mode
		
OP_TX_Mode_Repeat:
		BANKSEL		CANSTAT						; 0xF6E
		MOVF		CANSTAT,W
		Bank0
		MOVWF		OP_Mode
		BTFSC		OP_Mode,7
		GOTO		OP_TX_Mode_Repeat		
		CALL		Delay_10ms

		;==============================================================
		; Set CAN RX0 ID = 0x100 (11 Bits) = Gear / Byte3
		BANKSEL		CANCON						; 0xF6F
		MOVLW		B'10000000'
		MOVWF		CANCON						; Set Cnfiguration Mode
OP_Setting_RX_Mode_Repeat:
		BANKSEL		CANSTAT						; 0xF6E
		MOVF		CANSTAT,W
		Bank0
		MOVWF		OP_Mode
		BTFSS		OP_Mode,7
		GOTO		OP_Setting_RX_Mode_Repeat		
		
		BANKSEL		RXB0CON
		MOVLW		0x00
		MOVWF		RXB0CON
		
		BANKSEL		RXM0EIDH
		MOVLW		B'11111111'	
		MOVWF		RXM0EIDH
		BANKSEL		RXM0EIDL
		MOVLW		B'11111111'	
		MOVWF		RXM0EIDL
		BANKSEL		RXM0SIDH
		MOVLW		B'11111111'	
		MOVWF		RXM0SIDH
		BANKSEL		RXM0SIDL
		MOVLW		B'11100011'	
		MOVWF		RXM0SIDL
		;===============================================================
		;Can ID 100
		BANKSEL		RXF0EIDH
		MOVLW		B'00000000'	
		MOVWF		RXF0EIDH
		BANKSEL		RXF0EIDL
		MOVLW		B'00000000'	
		MOVWF		RXF0EIDL
		BANKSEL		RXF0SIDH
		MOVLW		B'00100000'	
		MOVWF		RXF0SIDH
		BANKSEL		RXF0SIDL
		MOVLW		B'00000000'	
		MOVWF		RXF0SIDL
		;===============================================================
		; Can ID 0x200 (Extra Vehicle CAN RX via RXF1 -> RXB0, FILHIT0=1)
		BANKSEL		RXF1EIDH
		MOVLW		B'00000000'
		MOVWF		RXF1EIDH
		BANKSEL		RXF1EIDL
		MOVLW		B'00000000'
		MOVWF		RXF1EIDL
		BANKSEL		RXF1SIDH
		MOVLW		EXT_CAN_RX_SIDH					; Set Extra RX ID = 0x200
		MOVWF		RXF1SIDH
		BANKSEL		RXF1SIDL
		MOVLW		EXT_CAN_RX_SIDL					; Set 11 Bits Standard Mode
		MOVWF		RXF1SIDL
		;===============================================================
		; Set CAN RX1 ID = 0x069 (11 Bits) = Speed / Byte0 & Byte1
		BANKSEL		RXB1CON
		MOVLW		0x00
		MOVWF		RXB1CON
		
		BANKSEL		RXM1EIDH
		MOVLW		B'11111111'	
		MOVWF		RXM1EIDH
		BANKSEL		RXM1EIDL
		MOVLW		B'11111111'	
		MOVWF		RXM1EIDL
		BANKSEL		RXM1SIDH
		MOVLW		B'11111111'	
		MOVWF		RXM1SIDH
		BANKSEL		RXM1SIDL
		MOVLW		B'11100011'	
		MOVWF		RXM1SIDL
		;-------------- Use RXF2 ~ RXF5
		BANKSEL		RXF2EIDH
		MOVLW		B'00000000'
		MOVWF		RXF2EIDH
		BANKSEL		RXF2EIDL
		MOVLW		B'00000000'
		MOVWF		RXF2EIDL
		BANKSEL		RXF2SIDH
		MOVLW		B'00001101'
		MOVWF		RXF2SIDH					; Set ID = 0x69 / Byre0 & Byte1
		BANKSEL		RXF2SIDL
		MOVLW		B'00100000'
		MOVWF		RXF2SIDL					; Set 11 Bits Mode
			
		BANKSEL		CANCON						; 0xF6F
		MOVLW		B'00000000'
		MOVWF		CANCON						; Set Normal Mode				
OP_RX_Mode_Repeat:
		BANKSEL		CANSTAT						; 0xF6E
		MOVF		CANSTAT,W
		Bank0
		MOVWF		OP_Mode
		BTFSC		OP_Mode,7
		GOTO		OP_RX_Mode_Repeat	
;==============================================================================
; Set Timer Mode 								
;	
		;========== Timer0 ( 16 Bit Timer )	
;		BANKSEL		TMR0H
;		MOVLW		Timer0_High_Byte_Value
;		MOVWF		TMR0H,0
		
;		BANKSEL		TMR0L
;		MOVLW		Timer0_Low_Byte_Value
;		MOVWF		TMR0L,0
		
;		BANKSEL		T0CON
;		MOVLW		B'00001000'
;		MOVWF		T0CON,0
		
		;========== Timer2 ( 8 Bit Timer )
		;16 * 4 Mhz / 4 / [16 x 16 x (249+1)] = 250 Hz
		BANKSEL		T2CON
		MOVLW		B'01111011'
		MOVWF		T2CON
		BANKSEL		PR2
		MOVLW		B'11111001'
		MOVWF		PR2
;==============================================================================
; Set ADC & Comparator		
;
		;========== Set ADC Function ( 12 Bit ADC )
;		BANKSEL		ANCON0
;		MOVLW		B'00010111'
;		MOVWF		ANCON0
		
;		BANKSEL		ADCON1
;		MOVLW		B'00000000'				
;		MOVWF		ADCON1,0
;		BANKSEL		ADCON2						; Set ADC = FOSC/64 = 8us
;		MOVLW		B'00100110'					; Initial ADC Control Register
;		MOVWF		ADCON2,0
		;ADRESH                 					; ADC High Byte
		;ADRESL                  					; ADC Low Byte

;==============================================================================
; Set Interrupt status
;
;		BANKSEL		INTCON
;		MOVLW		B'00100000'					; Bit7 = 0 / Disable all interrupt
										; Bit6 = 0 / Disable all peripheral interrupt
										; Bit5 = 1 / Disable Timer0 interrupt
										; Bit4 = 0 / Disable INT0 interrupt
										; Bit3 = 0 / Disable PortB Change interrupt
										; Bit2 = 0 / Clear Timer0 interrupt flag
										; Bit1 = 0 / Clear INT0 interrupt flag
										; Bit0 = 0 / Clear PortB Change interrupt flag
;		MOVWF		INTCON,0
		
;		BANKSEL		INTCON2
;		BCF		INTCON2,7,0
		
;		BANKSEL		INTCON3
;		MOVLW		B'00010000'					; Bit4 = 1 / Enablee INT2 interrupt
;		MOVWF		INTCON3,0
      	
		BANKSEL		PIE1
		MOVLW		B'00000010'					; Bit7 = 0 / Disable PSP interrupt
										; Bit6 = 1 / Enablee A/D interrupt
										; Bit5 = 0 / Disable RC1IE EUSART interrupt
										; Bit4 = 0 / Disable TX1IE EUSART interrupt
										; Bit1 = 0 / Disable Timer2 interrupt
										; Bit0 = 0 / Disable Timer1 interrupt
		MOVWF		PIE1           		
		
		BANKSEL		PIE5
		MOVLW		B'00000011'					; Bit7 = 0 /
										; Bit6 = 0 /
										; Bit5 = 0 /
										; Bit4 = 0 / Disable CAN TXB2 Interrupt
										; Bit3 = 0 / Disable CAN TXB1 Interrupt
										; Bit2 = 0 / Disable CAN TXB0 Interrupt
										; Bit1 = 1 / Enable CAN RXB1 Interrupt
										; Bit0 = 1 / Enable CAN RXB0 Interrupt
		MOVWF		PIE5
;==============================================================================
; Clear RAM Bank0 (00H - 4FH )
		Bank0								; Set RAM in Bank0
Clear_RAM:									; code sequence initializes all GPR's to 0x00       
										; unnecessary if initalizing all variables before use
		MOVLW		RAM_TOP	           				; initialize pointer
		BANKSEL		FSR0L
		MOVWF		FSR0L         					; to RAM	
		BANKSEL		FSR0H
		CLRF		FSR0H
Clear_RAM_Next:  
		BANKSEL		INDF0
		CLRF		INDF0        					; clear INDF register
		BANKSEL		FSR0L
		INCF		FSR0L,F						; inc pointer
		BTFSS		FSR0L,6       						
		GOTO		Clear_RAM_Next					; no clear next   
;Continue:                      						; yes continue												
;===============================================================================
; Initial Define Value
		Bank0								; Set RAM in Bank0
		MOVLW		D'125'
		MOVWF		Timer2_Counter1
		MOVLW		D'25'
		MOVWF		Timer2_Counter2
		CLRF		Mode_Counter
		CLRF		Gear_Register
		CLRF		Speed_Register_Low
		CLRF		Speed_Register_High

		
