;******************************************************************************
; RAM Status
;******************************************************************************
;==============================================================================
; Use Value
; Use ( 80H ~ A0H ) For LCD Memory BY MP1 Register
ROM_TOP				EQU	0x0000					; Pic18F25K80 Resr Vector
ROM_END				EQU	0x7FFF					; Pic18F25K80 = 32K 
RAM_TOP				EQU	0x00					; Pic18F25K80 RAM Address = 0x00
Interrupt_Vector		EQU	0x18

No_Key				EQU	0x00
Top_Key				EQU	0x20
Bottom_Key  			EQU	0x10

;==============================================================================
; Extra Vehicle CAN RX (RXF1 -> RXB0) & ZLG Echo TX (TXB1) Configurable IDs
; Standard 11-bit ID packing: SIDH = (ID >> 3), SIDL = ((ID & 0x07) << 5)
; Default RX ID = 0x200 -> SIDH = 0x40 (B'01000000'), SIDL = 0x00 (B'00000000')
; Default Echo TX ID = 0x201 -> SIDH = 0x40 (B'01000000'), SIDL = 0x20 (B'00100000')
EXT_CAN_RX_SIDH			EQU	B'01000000'				; Default RX ID = 0x200
EXT_CAN_RX_SIDL			EQU	B'00000000'				; 11-bit Standard Mode
EXT_CAN_ECHO_SIDH		EQU	B'01000000'				; Default Echo TX ID = 0x201
EXT_CAN_ECHO_SIDL		EQU	B'00100000'				; 11-bit Standard Mode
			
;TXB0_IDL_Data			EQU	20H
;TXB0_IDH_Data			EQU	42H	
;TXB0_DLC			EQU	B'00001000'	
;TXB0_D0	    			EQU	0x00
;TXB0_D1	    			EQU	0x00
;TXB0_D2	    			EQU	0x00
;TXB0_D3	    			EQU	0x68
;TXB0_D4	    			EQU	0x99
;TXB0_D5	    			EQU	0x99
;TXB0_D6	    			EQU	0x00
;TXB0_D7	    			EQU	0x65			
			
;Timer0_High_Byte_Value		EQU	0xFF					; 64MHz /4/1/256 = 62.5k Hz / 65536 - 256 = 65280 (FF00)
;Timer0_Low_Byte_Value		EQU	0x00				
;PWM_Mode_Value			EQU	D'250'					; 62.5k Hz / 250 = 250 Hz
;ADC_Mode_Value			EQU	D'1'					; 250 Hz / 1 = 250 Hz				;
;Pedal_Table_Min			EQU	D'50'	
;Pedal_Table_Max			EQU	D'225'			
;Pedal_BANK			EQU	D'128'	
;Timer2_Interrupt_Count		EQU	D'250'					; 400 Hz / 200 =2 Hz
;Error_Check_Count	    	EQU	D'2'					; 2 Hz / 2 = 1 Hz (1s)
;Error_Voltage			EQU	D'142'					; 2.8v , 142 = 10001110
;Division_Value			EQU	D'8'
;Error_temp			EQU	D'30'					; Differences on both temperature
;Min_temp			EQU	D'10'					; Differences on both temperature
;Limit_Temp			EQU	D'225'
;TPS_Error_Voltage		EQU	D'25'	
;TPS_Error_Voltage1		EQU	D'5'		
;Pedal_Error_Voltage		EQU	D'70'		
;===============================================================================
; Use Bank0 ( 20H ~ 5FH )
				
W_Temp				EQU	RAM_TOP
Status_Temp			EQU	RAM_TOP+0x01
Key_Buffer			EQU	RAM_TOP+0x02	
Key_Number			EQU	RAM_TOP+0x03
Key_Temp			EQU	RAM_TOP+0x04			
Key_Counter			EQU	RAM_TOP+0x05		
Mode_Counter			EQU	RAM_TOP+0x06
Mode_Buffer			EQU	RAM_TOP+0x07			
OP_Mode				EQU	RAM_TOP+0x08			
Timer2_Counter1			EQU	RAM_TOP+0x09		
Flag0				EQU	RAM_TOP+0x0A		
Motor_Counter			EQU	RAM_TOP+0x0B		
Timer2_Counter2			EQU	RAM_TOP+0x0C
			
;Mode_Temp			EQU	RAM_TOP+0x0D			
;TPS_Maintain			EQU	RAM_TOP+0x0E
;TPS_Backward			EQU	RAM_TOP+0x0F
			
BUF0	    			EQU	RAM_TOP+0x10
BUF1				EQU	RAM_TOP+0x11			
BUF2				EQU	RAM_TOP+0x12			
BUF3				EQU	RAM_TOP+0x13
BUF4				EQU	RAM_TOP+0x14
Delay_Counter1			EQU	RAM_TOP+0x15			
Delay_Counter2			EQU	RAM_TOP+0x16
Delay_Counter3			EQU	RAM_TOP+0x17
;Engine2_Value			EQU	RAM_TOP+0x18
;Engine1_Value			EQU	RAM_TOP+0x19	
;Engine1_Value_Buffer		EQU	RAM_TOP+0x1A
;Engine2_Value_Buffer		EQU	RAM_TOP+0x1B
;Error_Temp_Value		EQU	RAM_TOP+0x1C
;TPS_Value			EQU	RAM_TOP+0x1D
;TPS_Value_Buffer		EQU	RAM_TOP+0x1E
;TPS_Error_Voltage_Buffer	EQU	RAM_TOP+0x1F
	
Gear_Register			EQU	RAM_TOP+0x20
Speed_Register_Low		EQU	RAM_TOP+0x21
Speed_Register_High		EQU	RAM_TOP+0x22
Ext_CAN_D0			EQU	RAM_TOP+0x26				; Extra CAN RX Byte 0 (0x200)
Ext_CAN_D1			EQU	RAM_TOP+0x27				; Extra CAN RX Byte 1
Ext_CAN_D2			EQU	RAM_TOP+0x28				; Extra CAN RX Byte 2
Ext_CAN_D3			EQU	RAM_TOP+0x29				; Extra CAN RX Byte 3
Ext_CAN_D4			EQU	RAM_TOP+0x2A				; Extra CAN RX Byte 4
Ext_CAN_D5			EQU	RAM_TOP+0x2B				; Extra CAN RX Byte 5
Ext_CAN_D6			EQU	RAM_TOP+0x2C				; Extra CAN RX Byte 6
Ext_CAN_D7			EQU	RAM_TOP+0x2D				; Extra CAN RX Byte 7
Ext_CAN_DLC			EQU	RAM_TOP+0x2E				; Extra CAN RX DLC (0..8)
;==============================================================================
#DEFINE Mode_Change_Flag			Flag0,0			
#DEFINE Set_500ms_Flag				Flag0,1	
#DEFINE Set_Speed_Zero_Flag			Flag0,2
#DEFINE Gear_P_Status_Flag			Flag0,3		
#DEFINE Ext_CAN_RX_Flag				Flag0,4				; Latched on Extra CAN RX (0x200)
;==============================================================================		
; Macro Status
Bank0		MACRO
		BANKSEL		W_Temp
					ENDM
;==============================================================================					
Motor1_Off	MACRO
;		BANKSEL		PORTA
;		BCF		PORTA,0
;		BCF		PORTA,1
;		BSF		PORTA,2
		BANKSEL		LATA
		BCF		LATA,0
		BCF		LATA,1
		BSF		LATA,2
		Bank0
					ENDM
Motor1_Right	MACRO
;		BANKSEL		PORTA
;		BCF		PORTA,0
;		BSF		PORTA,1
;		BSF		PORTA,2
		BANKSEL		LATA
		BCF		LATA,0
		BSF		LATA,1
		BSF		LATA,2
		Bank0
					ENDM
Motor1_Left	MACRO
;		BANKSEL		PORTA
;		BSF		PORTA,0
;		BCF		PORTA,1
;		BCF		PORTA,2
		BANKSEL		LATA
		BSF		LATA,0
		BCF		LATA,1
		BCF		LATA,2
		Bank0
					ENDM
;==============================================================================					
Motor2_Off	MACRO
;		BANKSEL		PORTC
;		BCF		PORTC,3
;		BANKSEL		PORTB
;		BCF		PORTB,1
;		BSF		PORTB,2
		BANKSEL		LATC
		BCF		LATC,3
		BANKSEL		LATB
		BCF		LATB,1
		BSF		LATB,2
		Bank0
					ENDM
Motor2_Right	MACRO
;		BANKSEL		PORTC
;		BCF		PORTC,3
;		BANKSEL		PORTB
;		BSF		PORTB,1
;		BSF		PORTB,2
		BANKSEL		LATC
		BCF		LATC,3
		BANKSEL		LATB
		BSF		LATB,1
		BSF		LATB,2
		Bank0
					ENDM
Motor2_Left	MACRO
;		BANKSEL		PORTC
;		BSF		PORTC,3
;		BANKSEL		PORTB
;		BCF		PORTB,1
;		BCF		PORTB,2
		BANKSEL		LATC
		BSF		LATC,3
		BANKSEL		LATB
		BCF		LATB,1
		BCF		LATB,2
		Bank0
					ENDM
;==============================================================================					
Motor3_Off	MACRO
;		BANKSEL		PORTC
;		BCF		PORTC,0
;		BCF		PORTC,1
;		BSF		PORTC,2
		BANKSEL		LATC
		BCF		LATC,0
		BCF		LATC,1
		BSF		LATC,2
		Bank0
					ENDM
Motor3_Right	MACRO
;		BANKSEL		PORTC
;		BCF		PORTC,0
;		BSF		PORTC,1
;		BSF		PORTC,2
		BANKSEL		LATC
		BCF		LATC,0
		BSF		LATC,1
		BSF		LATC,2
		Bank0
					ENDM
Motor3_Left	MACRO
;		BANKSEL		PORTC
;		BSF		PORTC,0
;		BCF		PORTC,1
;		BCF		PORTC,2
		BANKSEL		LATC
		BSF		LATC,0
		BCF		LATC,1
		BCF		LATC,2
		Bank0
					ENDM					