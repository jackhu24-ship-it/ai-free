use anchor_lang::prelude::*;
use anchor_spl::token::{self, Mint, Token, TokenAccount, Transfer};

declare_id!("Ph4nt0mDvP111111111111111111111111111111111");

#[program]
pub mod phantom_dvp {
    use super::*;

    pub fn initialize_escrow(
        ctx: Context<InitializeEscrow>,
        initializer_amount: u64,
        expected_taker_amount: u64,
    ) -> Result<()> {
        let escrow = &mut ctx.accounts.escrow_account;
        escrow.initializer_key = *ctx.accounts.initializer.key;
        escrow.initializer_deposit_token_account = *ctx.accounts.initializer_deposit_token_account.to_account_info().key;
        escrow.initializer_receive_token_account = *ctx.accounts.initializer_receive_token_account.to_account_info().key;
        escrow.initializer_amount = initializer_amount;
        escrow.expected_taker_amount = expected_taker_amount;

        // 轉移發起方資產至 PDA 託管帳戶
        let cpi_accounts = Transfer {
            from: ctx.accounts.initializer_deposit_token_account.to_account_info(),
            to: ctx.accounts.vault_account.to_account_info(),
            authority: ctx.accounts.initializer.to_account_info(),
        };
        token::transfer(
            CpiContext::new(ctx.accounts.token_program.to_account_info(), cpi_accounts),
            initializer_amount,
        )?;

        msg!("PHANToM DvP Escrow Initialized: Vault Locked");
        Ok(())
    }

    pub fn execute_dvp(ctx: Context<ExecuteDvP>) -> Result<()> {
        let escrow = &ctx.accounts.escrow_account;

        // 1. Taker 轉移等額結算資產給 Initializer
        let cpi_taker_to_init = Transfer {
            from: ctx.accounts.taker_payment_token_account.to_account_info(),
            to: ctx.accounts.initializer_receive_token_account.to_account_info(),
            authority: ctx.accounts.taker.to_account_info(),
        };
        token::transfer(
            CpiContext::new(ctx.accounts.token_program.to_account_info(), cpi_taker_to_init),
            escrow.expected_taker_amount,
        )?;

        // 2. Vault PDA 釋放託管資產給 Taker
        let seeds = &[
            b"phantom_vault",
            ctx.accounts.escrow_account.to_account_info().key.as_ref(),
            &[ctx.bumps.vault_account],
        ];
        let signer_seeds = &[&seeds[..]];

        let cpi_vault_to_taker = Transfer {
            from: ctx.accounts.vault_account.to_account_info(),
            to: ctx.accounts.taker_receive_token_account.to_account_info(),
            authority: ctx.accounts.vault_account.to_account_info(),
        };
        token::transfer(
            CpiContext::new_with_signer(
                ctx.accounts.token_program.to_account_info(),
                cpi_vault_to_taker,
                signer_seeds,
            ),
            escrow.initializer_amount,
        )?;

        msg!("PHANToM DvP Atomic Settlement Completed");
        Ok(())
    }
}

#[derive(Accounts)]
pub struct InitializeEscrow<'info> {
    #[account(mut)]
    pub initializer: Signer<'info>,
    #[account(mut)]
    pub initializer_deposit_token_account: Account<'info, TokenAccount>,
    pub initializer_receive_token_account: Account<'info, TokenAccount>,
    #[account(
        init,
        payer = initializer,
        space = 8 + 32 + 32 + 32 + 8 + 8
    )]
    pub escrow_account: Account<'info, EscrowState>,
    #[account(
        init,
        payer = initializer,
        seeds = [b"phantom_vault", escrow_account.key().as_ref()],
        bump,
        token::mint = mint_asset,
        token::authority = vault_account
    )]
    pub vault_account: Account<'info, TokenAccount>,
    pub mint_asset: Account<'info, Mint>,
    pub system_program: Program<'info, System>,
    pub token_program: Program<'info, Token>,
}

#[derive(Accounts)]
pub struct ExecuteDvP<'info> {
    #[account(mut)]
    pub taker: Signer<'info>,
    #[account(mut)]
    pub taker_payment_token_account: Account<'info, TokenAccount>,
    #[account(mut)]
    pub taker_receive_token_account: Account<'info, TokenAccount>,
    #[account(mut)]
    pub initializer_receive_token_account: Account<'info, TokenAccount>,
    #[account(
        mut,
        close = taker,
        has_one = initializer_receive_token_account
    )]
    pub escrow_account: Account<'info, EscrowState>,
    #[account(
        mut,
        seeds = [b"phantom_vault", escrow_account.key().as_ref()],
        bump
    )]
    pub vault_account: Account<'info, TokenAccount>,
    pub token_program: Program<'info, Token>,
}

#[account]
pub struct EscrowState {
    pub initializer_key: Pubkey,
    pub initializer_deposit_token_account: Pubkey,
    pub initializer_receive_token_account: Pubkey,
    pub initializer_amount: u64,
    pub expected_taker_amount: u64,
}