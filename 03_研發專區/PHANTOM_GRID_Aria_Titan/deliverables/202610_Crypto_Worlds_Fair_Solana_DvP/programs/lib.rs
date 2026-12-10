// programs/phantom_grid_dvp/src/lib.rs  (HARDENED rewrite; original draft kept as lib.rs.original)
// PHANToM GRID :: Atomic DvP Settlement (Solana, Anchor, Token-2022 / SPL via token_interface)
//
// NOTES / DISCLAIMERS
// - "JPM DvP compatible" here ONLY means: both legs use `transfer_checked` inside ONE
//   transaction (atomic two-leg delivery-versus-payment pattern). It is NOT JPM-certified
//   or endorsed by JPMorgan in any way.
// - ZDR (Zero-Data-Residency) is an OFF-CHAIN behavior and is NOT implemented in this contract.
// - Clock: Solana's on-chain clock (`unix_timestamp`) has SECOND-level precision. A 50 ms
//   drift bound cannot be enforced on-chain; that tight bound belongs to the off-chain FSM.
//   On-chain we only enforce a coarse, configurable window (MAX_DRIFT_SECS).
// - declare_id! below is a PLACEHOLDER: it is a syntactically valid 32-byte base58 key but
//   nobody holds its private key. Replace with `anchor keys list` output before deployment.
// - STATUS: not compiled/verified in the authoring environment unless the audit receipt says so.
use anchor_lang::prelude::*;
use anchor_lang::solana_program::hash::hashv;
use anchor_spl::token_interface::{self, Mint, TokenAccount, TokenInterface, TransferChecked};

// PLACEHOLDER program id (valid 32-byte base58, no known keypair). Replace before deploy.
declare_id!("Ph4ntomDvP111111111111111111111111111111111");

/// Max allowed |on-chain unix_timestamp - epoch_timestamp_secs| in seconds (configurable const).
pub const MAX_DRIFT_SECS: i64 = 2;

#[program]
pub mod phantom_grid_dvp {
    use super::*;

    pub fn execute_atomic_dvp_with_anchor(
        ctx: Context<ExecuteAtomicDvP>,
        token_amount: u64,
        payment_amount: u64,
        geodesic_curvature_proof: [u8; 32],
        epoch_timestamp_secs: i64,
    ) -> Result<()> {
        require!(token_amount > 0 && payment_amount > 0, DvPError::ZeroAmount);

        // 1. Coarse time-window check (second precision; see header note).
        let now = Clock::get()?.unix_timestamp;
        let drift = now
            .checked_sub(epoch_timestamp_secs)
            .ok_or(DvPError::MathOverflow)?
            .checked_abs()
            .ok_or(DvPError::MathOverflow)?;
        require!(drift <= MAX_DRIFT_SECS, DvPError::TemporalDriftExceeded);

        // 2. On-chain verifiable commitment:
        //    proof == sha256(token_amount || payment_amount || epoch_ts || buyer || seller)
        let expected = hashv(&[
            &token_amount.to_le_bytes(),
            &payment_amount.to_le_bytes(),
            &epoch_timestamp_secs.to_le_bytes(),
            ctx.accounts.buyer.key().as_ref(),
            ctx.accounts.seller.key().as_ref(),
        ]);
        require!(
            expected.to_bytes() == geodesic_curvature_proof,
            DvPError::InvalidManifoldProof
        );

        // 3. Replay protection: settlement_record PDA (seed = proof) is `init`-ed by the
        //    accounts struct; a second use of the same proof fails at account creation.
        let rec = &mut ctx.accounts.settlement_record;
        rec.proof = geodesic_curvature_proof;
        rec.settled_at = now;
        rec.bump = ctx.bumps.settlement_record;

        // 4. Atomic two legs (any failure reverts the whole transaction).
        // Leg A: delivery (token vault -> buyer)
        token_interface::transfer_checked(
            CpiContext::new(
                ctx.accounts.token_program.to_account_info(),
                TransferChecked {
                    from: ctx.accounts.seller_token_vault.to_account_info(),
                    mint: ctx.accounts.token_mint.to_account_info(),
                    to: ctx.accounts.buyer_token_account.to_account_info(),
                    authority: ctx.accounts.escrow_authority.to_account_info(),
                },
            ),
            token_amount,
            ctx.accounts.token_mint.decimals,
        )?;
        // Leg B: payment (buyer payment vault -> seller)
        token_interface::transfer_checked(
            CpiContext::new(
                ctx.accounts.token_program.to_account_info(),
                TransferChecked {
                    from: ctx.accounts.buyer_payment_vault.to_account_info(),
                    mint: ctx.accounts.payment_mint.to_account_info(),
                    to: ctx.accounts.seller_payment_account.to_account_info(),
                    authority: ctx.accounts.escrow_authority.to_account_info(),
                },
            ),
            payment_amount,
            ctx.accounts.payment_mint.decimals,
        )?;

        msg!("PHANToM DvP settled. drift_secs={}", drift);
        Ok(())
    }
}

#[account]
pub struct SettlementRecord {
    pub proof: [u8; 32],
    pub settled_at: i64,
    pub bump: u8,
}

impl SettlementRecord {
    pub const SPACE: usize = 8 + 32 + 8 + 1;
}

#[derive(Accounts)]
#[instruction(token_amount: u64, payment_amount: u64, geodesic_curvature_proof: [u8; 32])]
pub struct ExecuteAtomicDvP<'info> {
    #[account(mut)]
    pub escrow_authority: Signer<'info>,
    /// CHECK: only its pubkey is used (commitment + owner constraints)
    pub buyer: UncheckedAccount<'info>,
    /// CHECK: only its pubkey is used (commitment + owner constraints)
    pub seller: UncheckedAccount<'info>,
    pub token_mint: InterfaceAccount<'info, Mint>,
    pub payment_mint: InterfaceAccount<'info, Mint>,
    #[account(mut,
        constraint = seller_token_vault.mint == token_mint.key() @ DvPError::AccountMismatch,
        constraint = seller_token_vault.owner == escrow_authority.key() @ DvPError::AccountMismatch)]
    pub seller_token_vault: InterfaceAccount<'info, TokenAccount>,
    #[account(mut,
        constraint = buyer_token_account.mint == token_mint.key() @ DvPError::AccountMismatch,
        constraint = buyer_token_account.owner == buyer.key() @ DvPError::AccountMismatch)]
    pub buyer_token_account: InterfaceAccount<'info, TokenAccount>,
    #[account(mut,
        constraint = buyer_payment_vault.mint == payment_mint.key() @ DvPError::AccountMismatch,
        constraint = buyer_payment_vault.owner == escrow_authority.key() @ DvPError::AccountMismatch)]
    pub buyer_payment_vault: InterfaceAccount<'info, TokenAccount>,
    #[account(mut,
        constraint = seller_payment_account.mint == payment_mint.key() @ DvPError::AccountMismatch,
        constraint = seller_payment_account.owner == seller.key() @ DvPError::AccountMismatch)]
    pub seller_payment_account: InterfaceAccount<'info, TokenAccount>,
    #[account(init, payer = escrow_authority, space = SettlementRecord::SPACE,
        seeds = [b"settlement", geodesic_curvature_proof.as_ref()], bump)]
    pub settlement_record: Account<'info, SettlementRecord>,
    pub token_program: Interface<'info, TokenInterface>,
    pub system_program: Program<'info, System>,
}

#[error_code]
pub enum DvPError {
    #[msg("Timestamp outside allowed on-chain window (second precision)")]
    TemporalDriftExceeded,
    #[msg("Invalid proof: does not match commitment hash")]
    InvalidManifoldProof,
    #[msg("Amount must be greater than zero")]
    ZeroAmount,
    #[msg("Token account mint/owner mismatch")]
    AccountMismatch,
    #[msg("Arithmetic overflow")]
    MathOverflow,
}
