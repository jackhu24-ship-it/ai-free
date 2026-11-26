;******************************************************************************
Interrupt:	
		Bank0		
		MOVWF		W_Temp
		SWAPF		STATUS,W
		MOVWF		Status_Temp		                        ; SAVE STATUS
		
		BANKSEL		PIR1
		BTFSC	        PIR1,TMR2IF
		CALL		Timer2_Interrupt    
			
		BANKSEL	        PIR5
		BTFSC		PIR5,0
		CALL		CAN_RXB0_Interrupt
		
		BANKSEL	        PIR5
		BTFSC		PIR5,1
		CALL	        CAN_RXB1_Interrupt
	
Interrupt1:		
		Bank0		
		SWAPF		Status_Temp,W
		MOVWF	        STATUS			                        ; RESTORE STATUS
		SWAPF		W_Temp,F
		SWAPF	        W_Temp,W				        ; RESTORE W		
		RETFIE          	          				; return from interrupt
;===============================================================================
; Set CAN RX1 ID = 0x069 (11 Bits) = Speed / Byte0 & Byte1		
CAN_RXB1_Interrupt:
			
;		BANKSEL		PORTB
;		MOVLW		0x80
;		XORWF		PORTB,F
		
		BANKSEL		RXB1D0
		MOVF		RXB1D0,W
		Bank0
		MOVWF		Speed_Register_Low
		
		BANKSEL		RXB1D1
		MOVF		RXB1D1,W
		Bank0
		MOVWF		Speed_Register_High

		BANKSEL		RXB1CON
		BCF		RXB1CON,7
		BANKSEL		PIR5
		BCF	        PIR5,RXB1IF
		Bank0
		RETURN
;===============================================================================
; Set CAN RX0 ID = 0x100 (11 Bits) = Gear / Byte3		
CAN_RXB0_Interrupt:
    
;		BANKSEL		PORTB
;		MOVLW		0x40
;		XORWF		PORTB,F
		
		BANKSEL		RXB0D3
		MOVF		RXB0D3,W
		Bank0
		MOVWF		Gear_Register
		
		BANKSEL		RXB0CON
		BCF		RXB0CON,7
		BANKSEL		PIR5
		BCF	        PIR5,RXB0IF
		Bank0
		RETURN		
;===============================================================================
INT2_Interrupt:	
	
		RETURN
;===============================================================================
; 16 * 4 Mhz / 4 / [16 x 16 x (249+1)] = 250 Hz		
Timer2_Interrupt:	
		BANKSEL		PIR1
		BCF	        PIR1,TMR2IF
		;========== 250Hz Work to do Keyscan
		;========== Start Scan Key
		BANKSEL		PORTB
		MOVF		PORTB,W
		ANDLW		B'00110000'
		XORLW		B'00110000'
		BZ		No_Key_Work
		;========== Key in Function
		Bank0
		MOVWF		BUF0						; Save Key_in Value
		SUBWF		Key_Temp,W
		BZ		Old_Key_Work
		;========== New Key
		MOVF		BUF0,W
		MOVWF		Key_Temp					; Get New Key Value
		CLRF		Key_Counter
Old_Key_Work:
		INCF		Key_Counter,F
		MOVLW		D'50'
		SUBWF		Key_Counter,W					; Key bouch 250/50 = 5Hz
		BNC		Scan_END
		;========== Real Key
		MOVF		Key_Temp,W
		MOVWF		Key_Buffer
		GOTO		Real_Key_Out
No_Key_Work:
		Bank0
		MOVF		Key_Buffer,W
		MOVWF		Key_Number					; Get Key Number
		CLRF		Key_Temp					;
		CLRF		Key_Buffer					;
Real_Key_Out:
		CLRF		Key_Counter					; Clear counter
Scan_END:
		;============== 250 Hz
		Bank0
		DECFSZ		Timer2_Counter2,F
		GOTO		Timer2_Interrupt1
		;============== 10 Hz
		MOVLW		D'25'
		MOVWF		Timer2_Counter2
		BANKSEL		TXB0CON
		MOVLW		B'00001000'
		IORWF		TXB0CON,F
		Bank0
Timer2_Interrupt1:		
		BTFSS		Mode_Change_Flag
		GOTO		Timer2_Interrupt_END
		DECFSZ		Timer2_Counter1,F
		GOTO		Timer2_Interrupt_END
		MOVLW		D'125'
		MOVWF		Timer2_Counter1
		BSF		Set_500ms_Flag
Timer2_Interrupt_END:		
		RETURN
;===============================================================================
; 64MHz /4/1/256 = 62.5k Hz / 65536 - 256 = 65280 (FF00)
Timer0_Interrupt:

		RETURN
;===============================================================================
