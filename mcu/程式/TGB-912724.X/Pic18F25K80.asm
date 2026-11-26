;*******************************************************************************
;    Filename: TGB-911745                                                 
;    Date: 2023/02/18                                                           
;    File Version: 1.0	
;    Company: Dai-Shuen							
;*******************************************************************************
	   LIST	         P=PIC18F25K80		                                ; list directive to define processor
#Include 	"Pic18F25K80.inc"                                                ; processor specific variable definitions
#Include 	"Use_Register.inc"
; CONFIG1L
; __config 0x300000
; CONFIG = _RETEN_OFF_1L & _INTOSCSEL_HIGH_1L & _SOSCSEL_DIG_1L  & _XINST_ON_1L
   
; CONFIG1L - 0x300000
  CONFIG  RETEN = OFF           ; VREG Sleep Enable bit (Ultra low-power regulator is Disabled (Controlled by REGSLP bit))
  CONFIG  INTOSCSEL = HIGH      ; LF-INTOSC Low-power Enable bit (LF-INTOSC in High-power mode during Sleep)
  CONFIG  SOSCSEL = DIG         ; SOSC Power Selection and mode Configuration bits (Digital (SCLKI) mode)
  CONFIG  XINST = ON            ; Extended Instruction Set (Enabled)

; CONFIG1H - 0x300001
  CONFIG  FOSC = HS2            ; Oscillator (HS oscillator (High power, 16 MHz - 25 MHz))
  CONFIG  PLLCFG = OFF          ; PLL x4 Enable bit (Disabled)
  CONFIG  FCMEN = OFF           ; Fail-Safe Clock Monitor (Disabled)
  CONFIG  IESO = OFF            ; Internal External Oscillator Switch Over Mode (Disabled)

; CONFIG2L
  CONFIG  PWRTEN = ON           ; Power Up Timer (Enabled)
  CONFIG  BOREN = OFF           ; Brown Out Detect (Disabled in hardware, SBOREN disabled)
  CONFIG  BORV = 0              ; Brown-out Reset Voltage bits (3.0V)
  CONFIG  BORPWR = HIGH         ; BORMV Power level (BORMV set to high power level)

; CONFIG2H
  CONFIG  WDTEN = OFF           ; Watchdog Timer (WDT disabled in hardware; SWDTEN bit disabled)
  CONFIG  WDTPS = 1             ; Watchdog Postscaler (1:1)

; CONFIG3H
  CONFIG  CANMX = PORTC         ; ECAN Mux bit (ECAN TX and RX pins are located on RC6 and RC7, respectively)
  CONFIG  MSSPMSK = MSK7        ; MSSP address masking (7 Bit address masking mode)
  CONFIG  MCLRE = OFF           ; Master Clear Enable (MCLR Disabled, RE3 Enabled)

; CONFIG4L
  CONFIG  STVREN = ON           ; Stack Overflow Reset (Enabled)
  CONFIG  BBSIZ = BB1K          ; Boot Block Size (2K word Boot Block size)

; CONFIG5L
  CONFIG  CP0 = ON             ; Code Protect 00800-01FFF (Enabled)
  CONFIG  CP1 = ON             ; Code Protect 02000-03FFF (Enabled)
  CONFIG  CP2 = ON             ; Code Protect 04000-05FFF (Enabled)
  CONFIG  CP3 = ON             ; Code Protect 06000-07FFF (Enabled)

; CONFIG5H
  CONFIG  CPB = OFF             ; Code Protect Boot (Disabled)
  CONFIG  CPD = OFF             ; Data EE Read Protect (Disabled)

; CONFIG6L
  CONFIG  WRT0 = OFF            ; Table Write Protect 00800-01FFF (Disabled)
  CONFIG  WRT1 = OFF            ; Table Write Protect 02000-03FFF (Disabled)
  CONFIG  WRT2 = OFF            ; Table Write Protect 04000-05FFF (Disabled)
  CONFIG  WRT3 = OFF            ; Table Write Protect 06000-07FFF (Disabled)

; CONFIG6H
  CONFIG  WRTC = OFF            ; Config. Write Protect (Disabled)
  CONFIG  WRTB = OFF            ; Table Write Protect Boot (Disabled)
  CONFIG  WRTD = OFF            ; Data EE Write Protect (Disabled)

; CONFIG7L
  CONFIG  EBTR0 = OFF           ; Table Read Protect 00800-01FFF (Disabled)
  CONFIG  EBTR1 = OFF           ; Table Read Protect 02000-03FFF (Disabled)
  CONFIG  EBTR2 = OFF           ; Table Read Protect 04000-05FFF (Disabled)
  CONFIG  EBTR3 = OFF           ; Table Read Protect 06000-07FFF (Disabled)

; CONFIG7H
  CONFIG  EBTRB = OFF           ; Table Read Protect Boot (Disabled)
;*******************************************************************************
; Reset Vector
;*******************************************************************************
MAIN		ORG		ROM_TOP					        ; processor reset vector
		GOTO		Start				                ; go to beginning of program
ISR		ORG		Interrupt_Vector				; interrupt vector location
		GOTO		Interrupt
		ORG		0x100
;*******************************************************************************
Start:
#Include	"Initial.inc"	
		BANKSEL		T2CON
		BSF	        T2CON,TMR2ON					; Start Timer2
		BANKSEL		INTCON
		BSF	        INTCON,GIE
		BSF		INTCON,PEIE
		Bank0
		MOVLW		D'20'
		MOVWF		Delay_Counter3
Start_Delay1:		
		CLRWDT
		CALL		Delay_10ms
		DECFSZ		Delay_Counter3,F
		GOTO		Start_Delay1	
Start_Check_Gear:		
		MOVF		Gear_Register,W
		ANDLW		0x07						; SUBLW 0x38
		BNZ		Start_Check_Gear_End
		BSF		Gear_P_Status_Flag
		MOVF		Mode_Counter,W
		MOVWF		Mode_Buffer
;		SUBLW		D'3'
		BNZ		Start_Check_Gear1				; Check is Not 2WD Mode Jump
		MOVLW		D'1'
		MOVWF		Mode_Counter					; Set 2WD RearLock Mode
		GOTO		Start_Check_Gear_End
Start_Check_Gear1:		
		MOVF		Mode_Counter,W
		SUBLW		D'2'
		BNZ		Start_Check_Gear_End				; Check is Not 4WD Mode Jump
		MOVLW		D'3'
		MOVWF		Mode_Counter					; Set 4WD RearLock Mode
Start_Check_Gear_End:    
		CALL		Top_Key_Work					; Get Mode Counter Status		
		Bank0
;*******************************************************************************
;Main
Main:			
		CLRWDT
		NOP
		NOP
		NOP
		NOP
		BTFSC		Set_500ms_Flag
		CALL		Motor_Sleep_Function
		;========== Check Speed Status
		MOVF		Speed_Register_High,W
		BNZ		Set_Speed_Not_Zero_Flag
		MOVF		Speed_Register_Low,W
		BNZ		Set_Speed_Not_Zero_Flag
		BSF		Set_Speed_Zero_Flag
		GOTO		Main_Check_Gear
Set_Speed_Not_Zero_Flag:
		BCF		Set_Speed_Zero_Flag
Main_Check_Gear:
		;========== Check Gear Status
		MOVF		Gear_Register,W
;		SUBLW		0x38
		ANDLW		0x07
		BNZ		Main_Check_Gear3
		BTFSC		Gear_P_Status_Flag
		GOTO		Main_Check_Key					; If is P Gear Status Jump
		BSF		Gear_P_Status_Flag
		MOVF		Mode_Counter,W
		MOVWF		Mode_Buffer
;		SUBLW		D'3'
		BNZ		Main_Check_Gear1				; Check is Not 2WD Mode Jump
		MOVLW		D'1'
		MOVWF		Mode_Counter					; Set 2WD RearLock Mode
		GOTO		Top_Key_Function1
Main_Check_Gear1:		
		MOVF		Mode_Counter,W
		SUBLW		D'2'
		BNZ		Main_Check_Key					; Check is Not 4WD Mode Jump
		MOVLW		D'3'
		MOVWF		Mode_Counter					; Set 4WD RearLock Mode
		GOTO		Top_Key_Function1
Main_Check_Gear3:
		BTFSS		Gear_P_Status_Flag
		GOTO		Main_Check_Key
		BCF		Gear_P_Status_Flag
		MOVF		Mode_Buffer,W
		MOVWF		Mode_Counter
		GOTO		Top_Key_Function1
Main_Check_Key:    
		;========== Check Key_in
		MOVF		Key_Number,W					; If Key_Number = 0 Jump Main
		BZ  		Main
		BTFSS		Set_Speed_Zero_Flag
		GOTO		Main2						; If Speed Not Zero Jump
		BTFSC		Gear_P_Status_Flag
		GOTO		Main2						; If is P Gear Status Jump
		;========== Key in Function
Main_Key_in:		
		SUBLW		Top_Key
		BZ		Top_Key_Function
		MOVF		Key_Number,W
		SUBLW		Bottom_Key
		BZ		Bottom_Key_Function
Main2:
		CLRF		Key_Number					; Clear Key in Number
		GOTO		Main
;===============================================================================
;
Top_Key_Function:
		INCF		Mode_Counter,F
		MOVF		Mode_Counter,W
		SUBLW		D'4'
		BZ		Top_Key_Function2
Top_Key_Function1:		
		CALL		Top_Key_Work
		GOTO		Main2
Top_Key_Function2:
		CLRF		Mode_Counter
		GOTO		Top_Key_Function1
;===============================================================================
;
Bottom_Key_Function:
		DECF		Mode_Counter,F
		BNC		Bottom_Key_Function2
Bottom_Key_Function1:    
		CALL		Bottom_Key_Work
		GOTO		Main2
Bottom_Key_Function2:		
		MOVLW		D'3'
		MOVWF		Mode_Counter
		GOTO		Bottom_Key_Function1		
;===============================================================================
Top_Key_Work:
		MOVF		Mode_Counter,W
		BZ		Top_Key_Work1
		SUBLW		D'1'
		BZ		Top_Key_Work2
		MOVF		Mode_Counter,W
		SUBLW		D'2'
		BZ		Top_Key_Work3
		MOVF		Mode_Counter,W
		SUBLW		D'3'
		BZ		Top_Key_Work4
;		MOVF		Mode_Counter,W
;		SUBLW		D'4'
;		BZ		Top_Key_Work5
		;============== Error Mode
		CALL		Disable_Motor
		CLRF		Mode_Counter
		GOTO		Top_Key_Work_END
Top_Key_Work1:
		;============== 2WD / Mode Counter = 0
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_2WD_Mode
;		CALL		Set_2WD_RearLock_Mode
		GOTO		Top_Key_Work_END
Top_Key_Work2:
		;============== 2WD RearLock / Mode Counter = 1
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_2WD_RearLock_Mode
;		CALL		Set_4WD_RearLock_Mode
		GOTO		Top_Key_Work_END
Top_Key_Work3:
		;============== 4WD RearLock / Mode Counter = 2
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_4WD_RearLock_Mode
;		CALL		Set_4WD_AllLock_Mode
		GOTO		Top_Key_Work_END
Top_Key_Work4:    
		;============== 4WD AllLock / Mode Counter = 3
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_4WD_AllLock_Mode
;		CALL		Set_2WD_Mode
;		GOTO		Top_Key_Work_END
;Top_Key_Work5:    
		;============== 4WD / Mode Counter = 4
;		CALL		Disable_Motor
;		CALL		Delay_10ms
;		CALL		Set_4WD_Mode	
Top_Key_Work_END:				
		RETURN
;===============================================================================
Bottom_Key_Work:
		MOVF		Mode_Counter,W
		BZ		Bottom_Key_Work1
		SUBLW		D'1'
		BZ		Bottom_Key_Work2
		MOVF		Mode_Counter,W
		SUBLW		D'2'
		BZ		Bottom_Key_Work3
		MOVF		Mode_Counter,W
		SUBLW		D'3'
		BZ		Bottom_Key_Work4
;		MOVF		Mode_Counter,W
;		SUBLW		D'4'
;		BZ		Bottom_Key_Work5
		;============== Error Mode
		CALL		Disable_Motor
		CLRF		Mode_Counter
		GOTO		Bottom_Key_Work_END
Bottom_Key_Work1:
		;============== 2WD RearLock / Mode Counter = 0
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_2WD_Mode
;		CALL		Set_2WD_RearLock_Mode
		GOTO		Bottom_Key_Work_END
Bottom_Key_Work2:
		;============== 4WD RearLock / Mode Counter = 1
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_2WD_RearLock_Mode
;		CALL		Set_4WD_RearLock_Mode
		GOTO		Bottom_Key_Work_END
Bottom_Key_Work3:
		;============== 4WD AllLock / Mode Counter = 2
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_4WD_RearLock_Mode
;		CALL		Set_4WD_AllLock_Mode
		GOTO		Bottom_Key_Work_END
Bottom_Key_Work4:    
		;============== 2WD / Mode Counter = 3
		CALL		Disable_Motor
		CALL		Delay_10ms
		CALL		Set_4WD_AllLock_Mode
;		CALL		Set_2WD_Mode
;		GOTO		Bottom_Key_Work_END
;Bottom_Key_Work5:    
		;============== 4WD / Mode Counter = 4
;		CALL		Disable_Motor
;		CALL		Delay_10ms
;		CALL		Set_4WD_Mode	
Bottom_Key_Work_END:	    
		RETURN		
;===============================================================================		
Disable_Motor:		
		Motor1_Off
		Motor2_Off
		Motor3_Off
		RETURN
;===============================================================================		
Set_2WD_RearLock_Mode:		
		BANKSEL		TXB0D1
		MOVLW		0x06						; 2WD RearLock Code
		MOVWF		TXB0D1
		CALL		Send_CANBUS_Code
Set_2WD_RearLock_Mode1:    
		Motor1_Right
		Motor2_Left
		Motor3_Left	    
		RETURN
;===============================================================================		
Set_4WD_RearLock_Mode:		
		BANKSEL		TXB0D1
		MOVLW		0x02						; 4WD RearLock Code
		MOVWF		TXB0D1  
		CALL		Send_CANBUS_Code
Set_4WD_RearLock_Mode1:    
		Motor1_Right
		Motor2_Right
		Motor3_Left	
		RETURN	
;===============================================================================		
Set_4WD_AllLock_Mode:		
		BANKSEL		TXB0D1
		MOVLW		0x22						; 4WD AllLock Code
		MOVWF		TXB0D1   

		CALL		Send_CANBUS_Code
Set_4WD_AllLock_Mode1:    
		Motor1_Right
		Motor2_Right
		Motor3_Right	
;		Motor1_Left							; Sample Ver
;		Motor2_Right
;		Motor3_Left
		RETURN		
;===============================================================================		
Set_2WD_Mode:		
		BANKSEL		TXB0D1
		MOVLW		0x04						; 2WD Code
		MOVWF		TXB0D1    
		CALL		Send_CANBUS_Code
Set_2WD_Mode1:    
		Motor1_Left
		Motor2_Left
		Motor3_Left	
		RETURN		
;===============================================================================		
Set_4WD_Mode:		
		BANKSEL		TXB0D1
		MOVLW		0x24						; 4WD Code
		MOVWF		TXB0D1    
		Bank0
		CALL		Send_CANBUS_Code
Set_4WD_Mode1:    
		Motor1_Left
		Motor2_Right
		Motor3_Left	
		RETURN		
;===============================================================================		
Send_CANBUS_Code:
;		BANKSEL		TXB0CON
;		MOVLW		B'00001000'
;		IORWF		TXB0CON,F
		Bank0
		BSF		Mode_Change_Flag
		CLRF		Motor_Counter
		RETURN
;===============================================================================		
Motor_Sleep_Function:		
		BCF		Set_500ms_Flag
		INCF		Motor_Counter,F
		MOVF		Motor_Counter,W
		SUBLW		D'6'
		BNZ		Motor_Sleep_Function2
;		BZ		Motor_Sleep_Function1
;		SUBLW		D'7'
;		BZ		Motor_Sleep_Function1
;		SUBLW		D'14'
;		BZ		Motor_Sleep_Function1
;		SUBLW		D'15'
;		BZ		Motor_Sleep_Function1
;		SUBLW		D'22'
;		BNZ		Motor_Sleep_Function2
		BCF		Mode_Change_Flag
		CLRF		Motor_Counter
		MOVLW		D'125'
		MOVWF		Timer2_Counter1
Motor_Sleep_Function1:		
		CALL		Disable_Motor
		RETURN
Motor_Sleep_Function2:		
		MOVF		Mode_Counter,W
		BZ		Motor_Sleep_Function3
		SUBLW		D'1'
		BZ		Motor_Sleep_Function4
		MOVF		Mode_Counter,W
		SUBLW		D'2'
		BZ		Motor_Sleep_Function5
		MOVF		Mode_Counter,W
		SUBLW		D'3'
		BZ		Motor_Sleep_Function6
;		MOVF		Mode_Counter,W
;		SUBLW		D'4'
;		BZ		Motor_Sleep_Function7
		GOTO		Motor_Sleep_Function1
Motor_Sleep_Function3:
		BANKSEL		TXB0D1
		MOVLW		0x04						; 2WD Code
		MOVWF		TXB0D1    
		Bank0
		CALL		Set_2WD_Mode1
;		CALL		Set_2WD_RearLock_Mode1
		RETURN
Motor_Sleep_Function4:
		BANKSEL		TXB0D1
		MOVLW		0x06						; 2WD RearLock Code
		MOVWF		TXB0D1
		Bank0
		CALL		Set_2WD_RearLock_Mode1
;		CALL		Set_4WD_RearLock_Mode1
		RETURN
Motor_Sleep_Function5:
		BANKSEL		TXB0D1
		MOVLW		0x02						; 4WD RearLock Code
		MOVWF		TXB0D1  
		Bank0
		CALL		Set_4WD_RearLock_Mode1
;		CALL		Set_4WD_AllLock_Mode1
		RETURN
Motor_Sleep_Function6:
		BANKSEL		TXB0D1
		MOVLW		0x22						; 4WD AllLock Code
		MOVWF		TXB0D1   
		Bank0
		CALL		Set_4WD_AllLock_Mode1
;		CALL		Set_2WD_Mode1
		RETURN
;Motor_Sleep_Function7:    
;		CALL		Set_4WD_Mode1
;		RETURN
;*******************************************************************************
Delay_10ms:
		Bank0
		CLRF		Delay_Counter1				
		MOVLW	        D'52'						; Delay	10ms
		MOVWF		Delay_Counter2
Delay_10ms_Repeat:	
		DECFSZ	        Delay_Counter1,F
		GOTO		Delay_10ms_Repeat	
		DECFSZ	        Delay_Counter2,F
		GOTO		Delay_10ms_Repeat
		RETURN
;*******************************************************************************
;Include File
#Include	"Interrupt.inc"
		ORG		ROM_END
		END